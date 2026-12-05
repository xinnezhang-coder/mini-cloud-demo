/**
 * 业务常量
 * 注意：云函数中也有一份分类白名单，修改分类时需要同步修改云函数。
 */
const CATEGORIES = [
  {
    name: '技术学习',
    key: 'tech',
    hint: '代码、工具与工程实践'
  },
  {
    name: '生活随笔',
    key: 'life',
    hint: '日常里的小小观察'
  },
  {
    name: '学习笔记',
    key: 'study',
    hint: '课程与阅读的整理'
  },
  {
    name: '其他',
    key: 'other',
    hint: '未被归类的灵感'
  }
];

const CATEGORY_NAMES = CATEGORIES.map(function (item) {
  return item.name;
});

const DEFAULT_CATEGORY = CATEGORY_NAMES[0];

function getCategory(name) {
  for (let i = 0; i < CATEGORIES.length; i++) {
    if (CATEGORIES[i].name === name) {
      return CATEGORIES[i];
    }
  }
  return {
    name: name || '其他',
    key: 'other',
    hint: '未被归类的灵感'
  };
}

module.exports = {
  CATEGORIES,
  CATEGORY_NAMES,
  DEFAULT_CATEGORY,
  getCategory
};