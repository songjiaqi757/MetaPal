const fs = require('fs');
const path = require('path');

function generateTree(dir, prefix = '', depth = 3, currentDepth = 0) {
  if (currentDepth > depth) return '';
  
  let items;
  try {
    items = fs.readdirSync(dir);
  } catch (error) {
    console.warn(`无法读取目录: ${dir}`, error.message);
    return '';
  }
  
  let output = '';
  
  items.forEach((item, index) => {
    // 跳过隐藏文件和指定目录
    if (item.startsWith('.') || ['node_modules', 'dist', 'build'].includes(item)) {
      return;
    }
    
    const fullPath = path.join(dir, item);
    const isLast = index === items.length - 1;
    
    let stats;
    try {
      stats = fs.statSync(fullPath);
    } catch (error) {
      // 如果文件/目录在读取后不存在了，跳过它
      console.warn(`无法获取状态: ${fullPath}`, error.message);
      return;
    }
    
    output += prefix + (isLast ? '└── ' : '├── ') + item + '\n';
    
    if (stats.isDirectory()) {
      const newPrefix = prefix + (isLast ? '    ' : '│   ');
      output += generateTree(fullPath, newPrefix, depth, currentDepth + 1);
    }
  });
  
  return output;
}

// 添加更多要忽略的目录
const IGNORE_DIRS = ['.git', 'node_modules', 'dist', 'build', '__pycache__', '.vscode', '.idea'];

// 改进版本，支持忽略更多目录
function generateTreeImproved(dir, prefix = '', depth = 3, currentDepth = 0) {
  if (currentDepth > depth) return '';
  
  let items;
  try {
    items = fs.readdirSync(dir);
  } catch (error) {
    console.warn(`无法读取目录: ${dir}`, error.message);
    return '';
  }
  
  // 过滤掉要忽略的目录和文件
  const filteredItems = items.filter(item => 
    !item.startsWith('.') && !IGNORE_DIRS.includes(item)
  );
  
  let output = '';
  
  filteredItems.forEach((item, index) => {
    const fullPath = path.join(dir, item);
    const isLast = index === filteredItems.length - 1;
    
    let stats;
    try {
      stats = fs.statSync(fullPath);
    } catch (error) {
      console.warn(`跳过无法访问的路径: ${fullPath}`);
      return;
    }
    
    output += prefix + (isLast ? '└── ' : '├── ') + item + '\n';
    
    if (stats.isDirectory()) {
      const newPrefix = prefix + (isLast ? '    ' : '│   ');
      output += generateTreeImproved(fullPath, newPrefix, depth, currentDepth + 1);
    }
  });
  
  return output;
}

try {
  const tree = generateTreeImproved('.', '', 3);
  const content = `# 项目结构\n\n\`\`\`\n${tree}\n\`\`\``;
  
  fs.writeFileSync('PROJECT_STRUCTURE.md', content);
  console.log('项目结构已成功生成到 PROJECT_STRUCTURE.md');
} catch (error) {
  console.error('生成项目结构时出错:', error);
}