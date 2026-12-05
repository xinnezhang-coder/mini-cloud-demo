const { decoratePost, formatPostTime } = require('./format');
const { resolveCoverUrls } = require('./cover');

// 列表不需要正文全文，减少一次查询的传输体积。
const LIST_FIELDS = {
  _id: true,
  title: true,
  cover: true,
  category: true,
  summary: true,
  authorId: true,
  authorName: true,
  createTime: true,
  updateTime: true,
  likes: true,
  views: true
};

function getDb() {
  return wx.cloud.database();
}

function buildPostsQuery(category, authorId) {
  const db = getDb();
  const conditions = {};
  if (category) conditions.category = category;
  if (authorId) conditions.authorId = authorId;

  let query = db.collection('posts');
  if (Object.keys(conditions).length) {
    query = query.where(conditions);
  }
  return query;
}

/**
 * 分页读取文章。首页、分类页、我的文章共用这一套查询逻辑。
 */
function fetchPosts(options) {
  const params = options || {};
  const page = Number(params.page) || 0;
  const pageSize = Math.min(Number(params.pageSize) || 10, 20);
  const category = params.category || '';
  const authorId = params.authorId || '';

  const countPromise = buildPostsQuery(category, authorId).count();
  const listPromise = buildPostsQuery(category, authorId)
    .orderBy('createTime', 'desc')
    .skip(page * pageSize)
    .limit(pageSize)
    .field(LIST_FIELDS)
    .get();

  return Promise.all([countPromise, listPromise]).then(function (results) {
    const total = results[0].total || 0;
    const rawList = results[1].data || [];
    const list = rawList.map(decoratePost);

    return resolveCoverUrls(list).then(function () {
      return {
        total: total,
        list: list,
        hasMore: page * pageSize + rawList.length < total
      };
    });
  });
}

/**
 * 读取“我的点赞”：先取点赞记录，再按点赞顺序组装文章。
 * 点赞记录使用服务端写入的 openid 字段，安全规则只允许读取自己的记录。
 */
function fetchMyLikes(options) {
  const params = options || {};
  const page = Number(params.page) || 0;
  const pageSize = Math.min(Number(params.pageSize) || 10, 20);
  const openid = params.openid || '';

  if (!openid) {
    return Promise.resolve({ total: 0, list: [], hasMore: false });
  }

  const db = getDb();
  function buildLikesQuery() {
    return db.collection('likes').where({ openid: openid });
  }

  return Promise.all([
    buildLikesQuery().count(),
    buildLikesQuery()
      .orderBy('createTime', 'desc')
      .skip(page * pageSize)
      .limit(pageSize)
      .get()
  ])
    .then(function (results) {
      const total = results[0].total || 0;
      const likeDocs = results[1].data || [];
      if (!likeDocs.length) {
        return { total: total, list: [], hasMore: false };
      }

      const ids = likeDocs.map(function (item) {
        return item.postId;
      }).filter(Boolean);

      if (!ids.length) {
        return { total: total, list: [], hasMore: page * pageSize + likeDocs.length < total };
      }

      return db
        .collection('posts')
        .where({
          _id: db.command.in(ids)
        })
        .field(LIST_FIELDS)
        .get()
        .then(function (postResult) {
          const postMap = {};
          (postResult.data || []).forEach(function (post) {
            postMap[post._id] = post;
          });

          const orderedPosts = [];
          likeDocs.forEach(function (like) {
            if (postMap[like.postId]) {
              const decorated = decoratePost(postMap[like.postId]);
              decorated.noteText = '赞于 ' + formatPostTime(like.createTime);
              orderedPosts.push(decorated);
            }
          });

          return resolveCoverUrls(orderedPosts).then(function () {
            return {
              total: total,
              list: orderedPosts,
              hasMore: page * pageSize + likeDocs.length < total
            };
          });
        });
    });
}

module.exports = {
  fetchPosts,
  fetchMyLikes
};