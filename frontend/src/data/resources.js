export const resourceCategories = [
  '全部',
  'Python 基础图解',
  '常见报错图解',
  '课堂演示视频',
  '入门语法视频',
  '代码纠错视频'
]

const syntaxVideoBase = 'https://player.bilibili.com/player.html?bvid=BV1V64y1h7mZ&p='
const debugVideoBase = 'https://player.bilibili.com/player.html?bvid=BV1VL5azYEcc&p='

export const resources = [
  {
    id: 'python-basics-map',
    title: 'Python 基础图解',
    category: 'Python 基础图解',
    type: 'image',
    description: '',
    mediaUrl: 'picture/基础图解1.png'
  },
  {
    id: 'traceback-map',
    title: '常见报错图解',
    category: '常见报错图解',
    type: 'image',
    description: '',
    mediaUrl: 'picture/常见报错图解1.png'
  },
  {
    id: 'syntax-starter-video-1',
    title: '第1集：Python入门介绍',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}1`
  },
  {
    id: 'syntax-starter-video-2',
    title: '第2集：Python环境搭建',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}2`
  },
  {
    id: 'syntax-starter-video-3',
    title: '第3集：第一个程序',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}3`
  },
  {
    id: 'syntax-starter-video-4',
    title: '第4集：变量与数据类型',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}4`
  },
  {
    id: 'syntax-starter-video-5',
    title: '第5集：变量命名规则',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}5`
  },
  {
    id: 'syntax-starter-video-6',
    title: '第6集：运算符',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}6`
  },
  {
    id: 'syntax-starter-video-7',
    title: '第7集：条件语句if',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}7`
  },
  {
    id: 'syntax-starter-video-8',
    title: '第8集：嵌套if语句',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}8`
  },
  {
    id: 'syntax-starter-video-9',
    title: '第9集：循环语句for',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}9`
  },
  {
    id: 'syntax-starter-video-10',
    title: '第10集：循环语句while',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}10`
  },
  {
    id: 'syntax-starter-video-11',
    title: '第11集：break和continue',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}11`
  },
  {
    id: 'syntax-starter-video-12',
    title: '第12集：嵌套循环',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}12`
  },
  {
    id: 'syntax-starter-video-13',
    title: '第13集：字符串基础',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}13`
  },
  {
    id: 'syntax-starter-video-14',
    title: '第14集：字符串索引与切片',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}14`
  },
  {
    id: 'syntax-starter-video-15',
    title: '第15集：字符串方法',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}15`
  },
  {
    id: 'syntax-starter-video-16',
    title: '第16集：列表基础',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}16`
  },
  {
    id: 'syntax-starter-video-17',
    title: '第17集：列表操作',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}17`
  },
  {
    id: 'syntax-starter-video-18',
    title: '第18集：元组',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}18`
  },
  {
    id: 'syntax-starter-video-19',
    title: '第19集：字典基础',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}19`
  },
  {
    id: 'syntax-starter-video-20',
    title: '第20集：字典操作',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}20`
  },
  {
    id: 'syntax-starter-video-21',
    title: '第21集：集合',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}21`
  },
  {
    id: 'syntax-starter-video-22',
    title: '第22集：函数定义',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}22`
  },
  {
    id: 'syntax-starter-video-23',
    title: '第23集：函数参数',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}23`
  },
  {
    id: 'syntax-starter-video-24',
    title: '第24集：返回值',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}24`
  },
  {
    id: 'syntax-starter-video-25',
    title: '第25集：变量作用域',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}25`
  },
  {
    id: 'syntax-starter-video-26',
    title: '第26集：lambda函数',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}26`
  },
  {
    id: 'syntax-starter-video-27',
    title: '第27集：模块与导入',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}27`
  },
  {
    id: 'syntax-starter-video-28',
    title: '第28集：文件操作',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}28`
  },
  {
    id: 'syntax-starter-video-29',
    title: '第29集：异常处理',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}29`
  },
  {
    id: 'syntax-starter-video-30',
    title: '第30集：类与对象',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}30`
  },
  {
    id: 'syntax-starter-video-31',
    title: '第31集：类的继承',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}31`
  },
  {
    id: 'syntax-starter-video-32',
    title: '第32集：迭代器与生成器',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}32`
  },
  {
    id: 'syntax-starter-video-33',
    title: '第33集：装饰器',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}33`
  },
  {
    id: 'syntax-starter-video-34',
    title: '第34集：常用内置函数',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}34`
  },
  {
    id: 'syntax-starter-video-35',
    title: '第35集：列表推导式',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}35`
  },
  {
    id: 'syntax-starter-video-36',
    title: '第36集：集合与字典推导式',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}36`
  },
  {
    id: 'syntax-starter-video-37',
    title: '第37集：Python入门总结',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${syntaxVideoBase}37`
  },
  {
    id: 'debugging-video-1',
    title: '第1集：常见错误类型',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}1`
  },
  {
    id: 'debugging-video-2',
    title: '第2集：SyntaxError解析',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}2`
  },
  {
    id: 'debugging-video-3',
    title: '第3集：NameError解决',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}3`
  },
  {
    id: 'debugging-video-4',
    title: '第4集：TypeError排查',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}4`
  },
  {
    id: 'debugging-video-5',
    title: '第5集：IndexError修复',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}5`
  },
  {
    id: 'debugging-video-6',
    title: '第6集：KeyError处理',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}6`
  },
  {
    id: 'debugging-video-7',
    title: '第7集：ValueError分析',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}7`
  },
  {
    id: 'debugging-video-8',
    title: '第8集：AttributeError定位',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}8`
  },
  {
    id: 'debugging-video-9',
    title: '第9集：ImportError解决',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}9`
  },
  {
    id: 'debugging-video-10',
    title: '第10集：FileNotFoundError',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}10`
  },
  {
    id: 'debugging-video-11',
    title: '第11集：ZeroDivisionError',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}11`
  },
  {
    id: 'debugging-video-12',
    title: '第12集：IndentationError',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}12`
  },
  {
    id: 'debugging-video-13',
    title: '第13集：TabError详解',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}13`
  },
  {
    id: 'debugging-video-14',
    title: '第14集：RecursionError',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}14`
  },
  {
    id: 'debugging-video-15',
    title: '第15集：MemoryError处理',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}15`
  },
  {
    id: 'debugging-video-16',
    title: '第16集：OverflowError',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}16`
  },
  {
    id: 'debugging-video-17',
    title: '第17集：StopIteration',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}17`
  },
  {
    id: 'debugging-video-18',
    title: '第18集：AssertionError',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}18`
  },
  {
    id: 'debugging-video-19',
    title: '第19集：UnicodeError',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}19`
  },
  {
    id: 'debugging-video-20',
    title: '第20集：LookupError',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}20`
  },
  {
    id: 'debugging-video-21',
    title: '第21集：环境配置错误',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}21`
  },
  {
    id: 'debugging-video-22',
    title: '第22集：版本兼容问题',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}22`
  },
  {
    id: 'debugging-video-23',
    title: '第23集：代码纠错总结',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: `${debugVideoBase}23`
  },
  {
    id: 'functions-map',
    title: 'Python 基础图解',
    category: 'Python 基础图解',
    type: 'image',
    description: '',
    mediaUrl: 'picture/基础图解2.png'
  },
  {
    id: 'syntax-error-map',
    title: '常见报错图解',
    category: '常见报错图解',
    type: 'image',
    description: '',
    mediaUrl: 'picture/常见报错图解2.png'
  },
  {
    id: 'classroom-demo-video-1',
    title: '课堂演示视频 1',
    category: '课堂演示视频',
    type: 'video',
    description: '',
    mediaUrl: 'video/0fed4c5175de051f534ad717e77360ae.mp4'
  },
  {
    id: 'classroom-demo-video-2',
    title: '课堂演示视频 2',
    category: '课堂演示视频',
    type: 'video',
    description: '',
    mediaUrl: 'video/57eca5d33db99d985c624dddc442c732.mp4'
  },
  {
    id: 'classroom-demo-video-3',
    title: '课堂演示视频 3',
    category: '课堂演示视频',
    type: 'video',
    description: '',
    mediaUrl: 'video/b1fdf10d35644c305c5cce5eb306a370.mp4'
  }
]

export const featuredResources = resources.slice(0, 4)
