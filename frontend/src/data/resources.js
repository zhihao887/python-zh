export const resourceCategories = [
  '全部',
  'Python 基础图解',
  '常见报错图解',
  '入门语法视频',
  '代码纠错视频'
]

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
    id: 'syntax-starter-video',
    title: '入门语法视频',
    category: '入门语法视频',
    type: 'bilibili',
    description: '',
    mediaUrl: 'https://player.bilibili.com/player.html?bvid=BV1V64y1h7mZ&p=1'
  },
  {
    id: 'debugging-video',
    title: '代码纠错视频',
    category: '代码纠错视频',
    type: 'bilibili',
    description: '',
    mediaUrl: 'https://player.bilibili.com/player.html?bvid=BV1csoPYaE7V'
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
  }
]

export const featuredResources = resources.slice(0, 4)