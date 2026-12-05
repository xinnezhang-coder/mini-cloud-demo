const { getCategory } = require('./constants');

function pad(value) {
  return value < 10 ? '0' + value : String(value);
}

function toDate(value) {
  if (!value) return null;
  if (value instanceof Date) {
    return isNaN(value.getTime()) ? null : value;
  }
  if (typeof value === 'object' && value.$date) {
    const fromServer = new Date(value.$date);
    return isNaN(fromServer.getTime()) ? null : fromServer;
  }
  if (typeof value === 'number') {
    const fromNumber = new Date(value);
    return isNaN(fromNumber.getTime()) ? null : fromNumber;
  }
  if (typeof value === 'string') {
    const normalized = value.indexOf('T') > -1 ? value : value.replace(/-/g, '/');
    const parsed = new Date(normalized);
    return isNaN(parsed.getTime()) ? null : parsed;
  }
  return null;
}

function formatDate(value) {
  const date = toDate(value);
  if (!date) return '';
  return date.getFullYear() + '.' + pad(date.getMonth() + 1) + '.' + pad(date.getDate());
}

function formatDateTime(value) {
  const date = toDate(value);
  if (!date) return '';
  return (
    date.getFullYear() +
    '年' +
    (date.getMonth() + 1) +
    '月' +
    date.getDate() +
    '日 ' +
    pad(date.getHours()) +
    ':' +
    pad(date.getMinutes())
  );
}

/**
 * 列表页的相对时间：刚刚 / N 分钟前 / 今天 HH:mm / 今年 MM.DD / YYYY.MM.DD
 */
function formatPostTime(value) {
  const date = toDate(value);
  if (!date) return '刚刚发布';

  const now = new Date();
  const diff = now.getTime() - date.getTime();

  if (diff >= 0 && diff < 60 * 1000) {
    return '刚刚';
  }
  if (diff >= 0 && diff < 60 * 60 * 1000) {
    return Math.floor(diff / (60 * 1000)) + ' 分钟前';
  }

  const sameDay =
    date.getFullYear() === now.getFullYear() &&
    date.getMonth() === now.getMonth() &&
    date.getDate() === now.getDate();

  if (sameDay) {
    return '今天 ' + pad(date.getHours()) + ':' + pad(date.getMinutes());
  }

  if (date.getFullYear() === now.getFullYear()) {
    return pad(date.getMonth() + 1) + '.' + pad(date.getDate());
  }

  return formatDate(date);
}

function getInitial(name) {
  const text = String(name || '云').trim();
  if (!text) return '云';
  const chars = Array.from(text);
  return chars[0].toUpperCase();
}

function excerpt(value, maxLength) {
  const text = String(value || '')
    .replace(/\r\n/g, '\n')
    .replace(/\s+/g, ' ')
    .trim();
  const limit = maxLength || 90;
  if (text.length <= limit) return text;
  return text.slice(0, limit).trim() + '…';
}

function countWords(value) {
  return String(value || '').replace(/\s/g, '').length;
}

/**
 * 按 Unicode 码点计数，避免 emoji 在前后端得到不同的长度结果。
 */
function charLength(value) {
  return Array.from(String(value || '')).length;
}

/**
 * 把数据库文档整理为页面可直接展示的字段，避免在 WXML 中写复杂表达式。
 */
function decoratePost(post) {
  const source = post || {};
  const category = getCategory(source.category);
  const content = String(source.content || '');
  const summarySource = String(source.summary || '').trim() || excerpt(content, 92);
  const likes = Number(source.likes);

  return Object.assign({}, source, {
    title: String(source.title || '未命名文章').trim(),
    summaryText: excerpt(summarySource, 100),
    authorName: String(source.authorName || '微信用户').trim() || '微信用户',
    authorInitial: getInitial(source.authorName),
    category: category.name,
    categoryKey: category.key,
    categoryHint: category.hint,
    timeText: formatPostTime(source.createTime || source.updateTime),
    detailTimeText: formatDateTime(source.createTime || source.updateTime),
    updateTimeText: formatDateTime(source.updateTime),
    views: Number(source.views) || 0,
    likes: likes > 0 ? likes : 0,
    wordCount: countWords(content),
    readingMinutes: Math.max(1, Math.ceil(countWords(content) / 380))
  });
}

module.exports = {
  toDate,
  formatDate,
  formatDateTime,
  formatPostTime,
  getInitial,
  excerpt,
  countWords,
  charLength,
  decoratePost
};