const fs = require('fs');
const path = require('path');

function generateTree(dir, prefix = '', depth = 3, currentDepth = 0) {
  if (currentDepth > depth) return '';
  
  const items = fs.readdirSync(dir);
  let output = '';
  
  items.forEach((item, index) => {
    if (item.startsWith('.') || ['node_modules', 'dist', 'build'].includes(item)) {
      return;
    }
    
    const fullPath = path.join(dir, item);
    const isLast = index === items.length - 1;
    const stats = fs.statSync(fullPath);
    
    output += prefix + (isLast ? '└── ' : '├── ') + item + '\n';
    
    if (stats.isDirectory()) {
      const newPrefix = prefix + (isLast ? '    ' : '│   ');
      output += generateTree(fullPath, newPrefix, depth, currentDepth + 1);
    }
  });
  
  return output;
}

const tree = generateTree('.', '', 3);
fs.writeFileSync('PROJECT_STRUCTURE.md', `# 项目结构\n\n\`\`\`\n${tree}\n\`\`\``);
console.log('项目结构已生成到 PROJECT_STRUCTURE.md');