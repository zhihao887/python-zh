export const resourceCategories = [
  '全部',
  'Python 基础图解',
  '常见报错图解',
  '入门语法视频',
  '代码纠错视频'
]

function svgData(title, subtitle, background, accent) {
  const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540">
      <rect width="960" height="540" fill="${background}"/>
      <rect x="72" y="70" width="816" height="400" rx="18" fill="#ffffff" opacity="0.9"/>
      <path d="M138 158h300M138 218h220M138 278h340M138 338h180" stroke="${accent}" stroke-width="22" stroke-linecap="round"/>
      <circle cx="720" cy="205" r="74" fill="${accent}" opacity="0.16"/>
      <path d="M690 196l42 25-42 25z" fill="${accent}"/>
      <text x="138" y="430" font-family="Arial, sans-serif" font-size="48" font-weight="700" fill="#1f2933">${title}</text>
      <text x="140" y="478" font-family="Arial, sans-serif" font-size="24" fill="#52616f">${subtitle}</text>
    </svg>
  `
  return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`
}

export const resources = [
  {
    id: 'python-basics-map',
    title: '变量、条件与循环图解',
    category: 'Python 基础图解',
    type: 'image',
    description: '用流程图理解 Python 初学阶段最常见的执行顺序。',
    mediaUrl: svgData('Python 基础图解', '变量 · 条件 · 循环', '#e7f4ef', '#176b5b')
  },
  {
    id: 'traceback-map',
    title: 'Traceback 报错定位图解',
    category: '常见报错图解',
    type: 'image',
    description: '把常见报错拆成错误类型、错误位置和修复方向。',
    mediaUrl: svgData('常见报错图解', '类型 · 位置 · 修复', '#fff4e7', '#c56a1a')
  },
  {
    id: 'syntax-starter-video',
    title: 'Python 入门语法视频',
    category: '入门语法视频',
    type: 'video',
    description: '面向零基础学生的语法入门占位视频。',
    mediaUrl: 'https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4',
    posterUrl: svgData('入门语法视频', '输入 · 输出 · 分支', '#eaf1ff', '#1f6feb')
  },
  {
    id: 'debugging-video',
    title: '代码纠错思路视频',
    category: '代码纠错视频',
    type: 'video',
    description: '从报错信息出发，学习如何逐步缩小问题范围。',
    mediaUrl: 'https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4',
    posterUrl: svgData('代码纠错视频', '复现 · 定位 · 修改', '#f1ecff', '#6b4eff')
  },
  {
    id: 'functions-map',
    title: '函数调用关系图',
    category: 'Python 基础图解',
    type: 'image',
    description: '用可视化方式理解参数、返回值和调用栈。',
    mediaUrl: svgData('函数调用图解', '参数 · 返回值 · 调用栈', '#e8f7fb', '#168aad')
  },
  {
    id: 'syntax-error-map',
    title: 'SyntaxError 快速排查',
    category: '常见报错图解',
    type: 'image',
    description: '适合初学者排查括号、冒号、缩进和引号问题。',
    mediaUrl: svgData('SyntaxError 排查', '缩进 · 冒号 · 括号', '#fff0f0', '#d64545')
  }
]

export const featuredResources = resources.slice(0, 4)
