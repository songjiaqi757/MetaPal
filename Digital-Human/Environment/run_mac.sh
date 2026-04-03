#!/bin/bash

# OpenAvatarChat Apple Silicon 一键运行脚本
# 适用于 M1/M2/M3 芯片的 Mac

set -e  # 遇到错误立即退出

echo "=========================================="
echo "OpenAvatarChat Apple Silicon 一键运行脚本"
echo "=========================================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查是否为 Apple Silicon
echo -e "${YELLOW}[1/9] 检查系统架构...${NC}"
ARCH=$(uname -m)
if [ "$ARCH" != "arm64" ]; then
    echo -e "${RED}错误: 此脚本仅适用于 Apple Silicon (M1/M2/M3) Mac${NC}"
    echo "您的系统架构是: $ARCH"
    exit 1
fi
echo -e "${GREEN}✓ 系统架构正确: $ARCH${NC}"

# 检查 Homebrew
echo -e "${YELLOW}[2/9] 检查 Homebrew...${NC}"
if ! command -v brew &> /dev/null; then
    echo "正在安装 Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi
echo -e "${GREEN}✓ Homebrew 已安装${NC}"

# 检查 Git LFS
echo -e "${YELLOW}[3/9] 检查 Git LFS...${NC}"
if ! brew list git-lfs &> /dev/null; then
    echo "正在安装 Git LFS..."
    brew install git-lfs
    git lfs install
else
    echo -e "${GREEN}✓ Git LFS 已安装${NC}"
fi

# 检查 Python 3.11
echo -e "${YELLOW}[4/9] 检查 Python 3.11...${NC}"
if ! brew list python@3.11 &> /dev/null; then
    echo "正在安装 Python 3.11..."
    brew install python@3.11
else
    echo -e "${GREEN}✓ Python 3.11 已安装${NC}"
fi

# 检查 uv
echo -e "${YELLOW}[5/9] 检查 uv...${NC}"
if ! command -v uv &> /dev/null; then
    echo "正在安装 uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    # 刷新环境变量
    export PATH="$HOME/.local/bin:$PATH"
else
    echo -e "${GREEN}✓ uv 已安装${NC}"
fi

# 确保 uv 在 PATH 中
export PATH="$HOME/.local/bin:$PATH"

# 更新 Git 子模块
echo -e "${YELLOW}[6/9] 更新 Git 子模块...${NC}"
git submodule update --init --recursive --depth 1
echo -e "${GREEN}✓ 子模块已更新${NC}"

# 检查虚拟环境
echo -e "${YELLOW}[7/9] 检查虚拟环境...${NC}"
if [ ! -d ".venv" ]; then
    echo "创建虚拟环境..."
    uv venv --python 3.11.11
fi
source .venv/bin/activate
echo -e "${GREEN}✓ 虚拟环境已激活${NC}"

# 检查依赖
echo -e "${YELLOW}[8/9] 检查依赖...${NC}"
if ! python -c "import torch" &> /dev/null; then
    echo "安装 PyTorch..."
    echo "使用国内镜像源加速下载..."
    uv pip install torch torchvision torchaudio -i https://pypi.tuna.tsinghua.edu.cn/simple
    echo -e "${GREEN}✓ PyTorch 已安装${NC}"
fi

# 安装构建依赖
echo "安装构建依赖..."
uv pip install setuptools wheel -i https://pypi.tuna.tsinghua.edu.cn/simple
echo -e "${GREEN}✓ 构建依赖已安装${NC}"

# 验证 MPS 可用性
python -c "import torch; print(f'MPS available: {torch.backends.mps.is_available()}')" || {
    echo -e "${RED}警告: PyTorch MPS 不可用，性能可能受影响${NC}"
}

# 安装项目依赖（仅LAM模式所需）
echo -e "${YELLOW}安装LAM模式依赖...${NC}"
uv pip install dashscope>=1.23.1 funasr~=1.2.3 -i https://pypi.tuna.tsinghua.edu.cn/simple
echo -e "${GREEN}✓ LAM模式依赖已安装${NC}"

# 检查模型
echo -e "${YELLOW}[9/9] 检查模型文件...${NC}"
if [ ! -d "models/wav2vec2-base-960h" ]; then
    echo "下载 wav2vec2 模型..."
    git clone --depth 1 https://www.modelscope.cn/AI-ModelScope/wav2vec2-base-960h.git ./models/wav2vec2-base-960h
fi

if [ ! -d "models/LAM_audio2exp" ] || [ ! -f "models/LAM_audio2exp/LAM_audio2exp_streaming.onnx" ]; then
    echo "下载 LAM_audio2exp 模型..."
    mkdir -p models/LAM_audio2exp
    cd models/LAM_audio2exp
    curl -O https://virutalbuy-public.oss-cn-hangzhou.aliyuncs.com/share/aigc3d/data/LAM/LAM_audio2exp_streaming.tar
    tar -xzvf LAM_audio2exp_streaming.tar
    rm LAM_audio2exp_streaming.tar
    cd ../..
fi
echo -e "${GREEN}✓ 模型文件已就绪${NC}"

# 检查 API Key
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}警告: .env 文件不存在${NC}"
    echo "请创建 .env 文件并添加您的 DASHSCOPE_API_KEY"
    echo "示例: DASHSCOPE_API_KEY=your_api_key_here"
    read -p "是否现在创建 .env 文件? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        read -p "请输入您的 API Key: " api_key
        echo "DASHSCOPE_API_KEY=$api_key" > .env
        echo -e "${GREEN}✓ .env 文件已创建${NC}"
    else
        echo -e "${RED}错误: 需要配置 API Key 才能运行${NC}"
        exit 1
    fi
fi

# 运行项目
echo -e "${GREEN}=========================================="
echo "准备就绪，启动 OpenAvatarChat..."
echo "==========================================${NC}"
uv run src/demo.py --config config/chat_with_lam.yaml
