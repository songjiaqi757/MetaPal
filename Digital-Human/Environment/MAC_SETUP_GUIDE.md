# OpenAvatarChat Mac 系统运行指南

## 🎯 Apple Silicon (M1/M2/M3) 用户快速开始

如果您使用的是 Apple Silicon Mac，请按照以下步骤快速开始：

1. **检查芯片类型**
   ```bash
   uname -m
   ```
   确认输出为 `arm64`

2. **安装基础工具**
   ```bash
   # 安装 Homebrew（如果尚未安装）
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

   # 安装 Git LFS
   brew install git-lfs
   git lfs install

   # 安装 Python 3.11
   brew install python@3.11

   # 安装 uv
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **项目设置**
   ```bash
   cd /Users/shaohui/Desktop/科研学习/LiwaPal/Digital-Human/OpenAvatarChat
   git submodule update --init --recursive --depth 1
   ```

4. **创建虚拟环境**
   ```bash
   uv venv --python 3.11.11
   source .venv/bin/activate
   ```

5. **安装 PyTorch（Apple Silicon 版本）**
   ```bash
   uv pip install torch torchvision torchaudio

   # 验证 MPS 可用性
   python3.11 -c "import torch; print(f'MPS available: {torch.backends.mps.is_available()}')"
   ```

6. **下载模型**
   ```bash
   mkdir -p models
   git clone --depth 1 https://www.modelscope.cn/AI-ModelScope/wav2vec2-base-960h.git ./models/wav2vec2-base-960h
   mkdir -p models/LAM_audio2exp
   cd models/LAM_audio2exp
   curl -O https://virutalbuy-public.oss-cn-hangzhou.aliyuncs.com/share/aigc3d/data/LAM/LAM_audio2exp_streaming.tar
   tar -xzvf LAM_audio2exp_streaming.tar
   rm LAM_audio2exp_streaming.tar
   cd ../..
   ```

7. **安装依赖**
   ```bash
   uv pip install setuptools pip
   uv run install.py --uv --config config/chat_with_lam.yaml
   ```

8. **配置 API Key**
   ```bash
   cat > .env << 'EOF'
   DASHSCOPE_API_KEY=your_api_key_here
   EOF
   ```

9. **运行项目**
   ```bash
   uv run src/demo.py --config config/chat_with_lam.yaml
   ```

## 一、系统要求

- 操作系统：macOS（支持 Intel 和 Apple Silicon 芯片）
- Python版本：3.11.7 或 3.11.11
- 内存：建议 16GB 以上（Apple Silicon 建议 16GB 或更高）
- 存储：至少 50GB 可用空间（用于存储模型）

### 查看您的 Mac 芯片类型
```bash
uname -m
```
- 输出 `x86_64`：Intel 芯片
- 输出 `arm64`：Apple Silicon 芯片（M1/M2/M3 等）

### Apple Silicon 特别说明
- Apple Silicon Mac（M1/M2/M3）使用 ARM 架构
- 需要使用 ARM 版本的 Python 和依赖包
- 某些依赖可能需要特殊处理
- 建议使用 Rosetta 2 运行 x86_64 版本的程序（如果遇到兼容性问题）

## 二、前置准备

### 1. 安装 Homebrew（如果尚未安装）
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 2. 安装 Git LFS
```bash
brew install git-lfs
git lfs install
```

### 3. 安装 Python 3.11
```bash
brew install python@3.11
```

#### Apple Silicon 用户注意
如果您使用的是 Apple Silicon Mac（M1/M2/M3），Homebrew 会自动安装 ARM 版本的 Python。如果您遇到兼容性问题，可以尝试使用 Rosetta 2 运行 x86_64 版本的 Python。

检查 Python 版本和架构：
```bash
python3.11 --version
python3.11 -c "import platform; print(platform.machine())"
```

### 4. 安装 uv（Python包管理工具）
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## 三、项目设置

### 1. 进入项目目录
```bash
cd /Users/shaohui/Desktop/科研学习/LiwaPal/Digital-Human/OpenAvatarChat
```

### 2. 更新 Git 子模块
```bash
git submodule update --init --recursive --depth 1
```

## 四、环境配置

### 1. 创建虚拟环境
```bash
uv venv --python 3.11.11
```

### 2. 激活虚拟环境
```bash
source .venv/bin/activate
```

### 3. 安装基础依赖
```bash
uv pip install setuptools pip
```

## 五、模型准备

### 1. 创建模型目录
```bash
mkdir -p models
```

### 2. 下载 LAM 相关模型

#### 下载 wav2vec2 模型
```bash
git clone --depth 1 https://www.modelscope.cn/AI-ModelScope/wav2vec2-base-960h.git ./models/wav2vec2-base-960h
```

#### 下载 LAM_audio2exp 模型
```bash
mkdir -p models/LAM_audio2exp
cd models/LAM_audio2exp
curl -O https://virutalbuy-public.oss-cn-hangzhou.aliyuncs.com/share/aigc3d/data/LAM/LAM_audio2exp_streaming.tar
tar -xzvf LAM_audio2exp_streaming.tar
rm LAM_audio2exp_streaming.tar
cd ../..
```

## 六、依赖安装

### 1. 安装项目依赖（仅安装LAM模式所需）
```bash
uv run install.py --uv --config config/chat_with_lam.yaml
```

### 2. Mac 特殊处理：移除 CUDA 依赖

由于 Mac 不支持 CUDA，需要修改相关文件：

#### 修改 LAM 处理器文件
打开文件：`src/handlers/avatar/lam/LAM_Audio2Expression/engines/infer.py`
删除所有 `.cuda()` 方法的调用

#### 修改依赖

**对于 Intel Mac：**
创建一个临时的 requirements 文件：
```bash
cat > requirements_mac.txt << 'EOF'
aiohttp~=3.11.12
aiortc~=1.12.0
dynaconf~=3.2.7
fastapi[standard]~=0.115.12
gradio~=5.9.1
librosa~=0.10.2
loguru~=0.7.3
modelscope>=1.25.0
numpy<=1.26.4
openai>=1.72.0
opencv-python-headless~=4.11.0
pip>=25.0.1
pyaml>=25.1.0
pydantic~=2.10.6
pyyaml~=6.0.2
scipy~=1.15.1
setuptools>=78.1.0
soundfile~=0.13.1
starlette~=0.41.3
tqdm~=4.67.1
typing-extensions~=4.12.2
uvicorn~=0.34.0
torch==2.8.0
torchvision
torchaudio
python-dotenv>=1.1.0
onnxruntime
EOF
```

**对于 Apple Silicon Mac (M1/M2/M3)：**
创建一个临时的 requirements 文件：
```bash
cat > requirements_mac.txt << 'EOF'
aiohttp~=3.11.12
aiortc~=1.12.0
dynaconf~=3.2.7
fastapi[standard]~=0.115.12
gradio~=5.9.1
librosa~=0.10.2
loguru~=0.7.3
modelscope>=1.25.0
numpy<=1.26.4
openai>=1.72.0
opencv-python-headless~=4.11.0
pip>=25.0.1
pyaml>=25.1.0
pydantic~=2.10.6
pyyaml~=6.0.2
scipy~=1.15.1
setuptools>=78.1.0
soundfile~=0.13.1
starlette~=0.41.3
tqdm~=4.67.1
typing-extensions~=4.12.2
uvicorn~=0.34.0
torch==2.8.0
torchvision
torchaudio
python-dotenv>=1.1.0
onnxruntime-silicon  # Apple Silicon 专用版本
EOF
```

#### 安装 PyTorch（Apple Silicon 特殊处理）

对于 Apple Silicon Mac，建议先单独安装 PyTorch 以确保使用正确的版本：

```bash
# 先安装 PyTorch（会自动安装正确的架构版本）
uv pip install torch torchvision torchaudio

# 验证 PyTorch 是否正确安装并使用 MPS 加速
python3.11 -c "import torch; print(f'PyTorch version: {torch.__version__}'); print(f'MPS available: {torch.backends.mps.is_available()}'); print(f'MPS built: {torch.backends.mps.is_built()}')"
```

如果输出显示 `MPS available: True`，说明 PyTorch 已正确配置并可以使用 Apple Silicon 的 GPU 加速。

#### 安装其他依赖

```bash
# 安装剩余依赖
uv pip install -r requirements_mac.txt --no-deps
uv pip install -r requirements_mac.txt
```

**注意：** 
- 对于 Apple Silicon，某些依赖可能需要从源码编译，这可能需要一些时间
- 如果遇到编译错误，可以尝试使用 Rosetta 2 运行 x86_64 版本
- onnxruntime-silicon 是专门为 Apple Silicon 优化的版本，性能更好

## 七、API 配置

### 1. 获取百炼 API Key
- 访问：https://bailian.console.aliyun.com/
- 注册并获取 API Key

### 2. 创建 .env 文件
```bash
cat > .env << 'EOF'
DASHSCOPE_API_KEY=your_api_key_here
EOF
```

将 `your_api_key_here` 替换为您的实际 API Key。

## 八、SSL 证书配置（仅局域网访问需要）

### 1. 生成自签名证书
```bash
bash scripts/create_ssl_certs.sh
```

### 2. 如果脚本不存在，手动创建：
```bash
mkdir -p ssl_certs
openssl req -x509 -newkey rsa:4096 -keyout ssl_certs/localhost.key -out ssl_certs/localhost.crt -days 365 -nodes -subj "/CN=localhost"
```

## 九、运行项目

### 1. 本机运行（推荐先尝试）
```bash
uv run src/demo.py --config config/chat_with_lam.yaml
```

### 2. 局域网访问
修改配置文件 `config/chat_with_lam.yaml`：
```yaml
service:
  host: "0.0.0.0"
  port: 8282
  cert_file: "ssl_certs/localhost.crt"
  cert_key: "ssl_certs/localhost.key"
```

然后运行：
```bash
uv run src/demo.py --config config/chat_with_lam.yaml
```

访问地址：`https://your-mac-ip:8282`

## 十、常见问题解决

### 1. 端口被占用
如果 8282 端口被占用，可以修改配置文件中的端口号。

### 2. 证书错误
- 本机访问使用 `http://localhost:8282`
- 局域网访问需要使用 `https://your-mac-ip:8282`

### 3. 模型下载失败
- 使用国内镜像：ModelScope
- 检查网络连接
- 确保使用 git lfs

### 4. 依赖安装失败
```bash
# 清理缓存重新安装
uv cache clean
uv pip install -r requirements_mac.txt
```

### 5. CUDA 相关错误
确保已按照上述步骤移除了所有 CUDA 相关依赖，并使用 CPU 版本的 onnxruntime。

### 6. Apple Silicon 特有问题

#### MPS 设备不可用
如果 PyTorch 检测不到 MPS 设备：
```bash
# 检查 macOS 版本
sw_vers
```
确保 macOS 版本 >= 12.0（Monterey）

#### 依赖编译失败
某些依赖在 Apple Silicon 上可能需要从源码编译：
```bash
# 清理缓存
uv cache clean

# 使用 --no-build-isolation 选项
uv pip install -r requirements_mac.txt --no-build-isolation
```

#### 性能问题
如果遇到性能问题，可以尝试：
1. 确保使用的是 Apple Silicon 优化的依赖版本
2. 检查 PyTorch 是否正确使用 MPS 加速
3. 减少并发数量（concurrent_limit）
4. 关闭不必要的后台应用

#### Rosetta 2 模式
如果遇到严重的兼容性问题，可以尝试在 Rosetta 2 模式下运行：
```bash
# 在终端中设置环境变量
export arch -x86_64

# 然后重新运行安装和启动命令
```

## 十一、功能说明

### chat_with_lam.yaml 配置说明

该配置包含以下组件：
- **LAM数字人**：端侧渲染，支持多路并发
- **SenseVoice**：语音识别（本地运行）
- **CosyVoice**：语音合成（使用百炼API）
- **LLM**：语言模型（使用百炼API）

### 配置参数说明

在 `config/chat_with_lam.yaml` 中可以调整：
- `concurrent_limit`: 最大并发路数（默认5）
- `connection_ttl`: 会话超时时间（默认900秒）
- `speaking_threshold`: 语音识别阈值
- `start_delay/end_delay`: 语音检测延迟参数

## 十二、性能优化建议

### 通用优化

1. **并发数调整**
   - 根据Mac性能调整 `concurrent_limit`
   - 建议从 1 开始逐步增加

2. **语音参数调整**
   - 降低 `speaking_threshold` 可提高灵敏度
   - 调整 `start_delay/end_delay` 可优化响应速度

3. **系统资源**
   - 关闭不必要的应用程序
   - 确保足够的可用内存

### Apple Silicon 特别优化

1. **利用 MPS 加速**
   - 确保 PyTorch 使用 MPS 后端
   - 在代码中适当使用 `.to('mps')` 将模型和 tensor 移动到 GPU
   - 验证 MPS 可用性：
   ```bash
   python3.11 -c "import torch; print(torch.backends.mps.is_available())"
   ```

2. **内存优化**
   - Apple Silicon 的统一内存架构可以高效处理大模型
   - 建议至少 16GB 内存，32GB 更佳
   - 监控内存使用，避免交换

3. **多核利用**
   - Apple Silicon 芯片拥有多个性能核心和效率核心
   - 可以调整线程数以充分利用多核性能
   - 在配置文件中设置适当的 worker 数量

4. **能耗管理**
   - 在高性能模式下运行可以获得最佳性能
   - 系统设置 > 电池 > 能源模式 > 高性能
   - 注意散热，长时间高负载可能需要外接散热设备

5. **依赖优化**
   - 使用 Apple Silicon 原生编译的依赖（如 onnxruntime-silicon）
   - 避免使用 Rosetta 2 转译的 x86_64 版本
   - 定期更新依赖以获得最新的优化

## 十三、测试验证

### 1. 访问测试
- 本机访问：http://localhost:8282
- 局域网访问：https://your-mac-ip:8282

### 2. 功能测试
1. 点击"开始对话"
2. 允许浏览器访问麦克风
3. 进行语音对话测试
4. 检查数字人响应

## 十四、故障排查

### 查看日志
运行时会输出详细日志，注意查看错误信息。

### 常见错误
1. **模型加载失败**
   - 检查模型文件完整性
   - 确认模型路径正确

2. **API调用失败**
   - 检查 API Key 是否正确
   - 确认网络连接正常

3. **音频问题**
   - 检查麦克风权限
   - 确认系统音频设置

## 十五、后续扩展

成功运行后，您可以：
1. 尝试其他配置文件（需要相应模型）
2. 自定义数字人形象
3. 调整系统参数优化性能
4. 探索更多功能

## 十六、获取帮助

- 查看项目 FAQ：docs/FAQ.md
- 提交 Issue：https://github.com/HumanAIGC-Engineering/OpenAvatarChat/issues
- 加入社区微信群（见 README）

---

**注意**：本指南针对 Mac 系统进行了特别优化，移除了 CUDA 相关依赖，主要使用 chat_with_lam.yaml 配置。其他配置可能需要额外调整。
