const app = getApp();
const { decoratePost } = require('../../utils/format');
const { resolveCoverUrls } = require('../../utils/cover');
const { callFunction, showError } = require('../../utils/cloud');

Page({
  data: {
    postId: '',
    post: null,
    loading: true,
    error: '',
    liked: false,
    likeLoading: false,
    coverBroken: false
  },

  onLoad(options) {
    let postId = '';
    try {
      postId = decodeURIComponent((options && options.id) || '');
    } catch (error) {
      postId = (options && options.id) || '';
    }

    if (!postId) {
      this.setData({
        loading: false,
        error: '缺少文章 ID，无法打开这篇文章。'
      });
      return;
    }

    this.setData({ postId: postId });
    this.loadPost();
  },

  onUnload() {
    this._unloaded = true;
  },

  async loadPost() {
    this.setData({ loading: true, error: '' });
    try {
      const db = wx.cloud.database();
      const result = await db.collection('posts').doc(this.data.postId).get();
      if (!result.data) {
        throw new Error('文章不存在');
      }

      const post = decoratePost(result.data);
      this.setData({
        post: post,
        loading: false,
        coverBroken: false
      });
      wx.setNavigationBarTitle({ title: '文章详情' });

      resolveCoverUrls([post]).then(() => {
        if (this._unloaded) return;
        this.setData({
          post: post,
          coverBroken: false
        });
      });

      this.incrementView();
      this.loadLikeState();
    } catch (error) {
      console.error('[detail] load failed:', error);
      this.setData({
        loading: false,
        error: '文章不存在、已被删除，或云数据库尚未正确配置。'
      });
    }
  },

  async incrementView() {
    try {
      const result = await callFunction('updateView', {
        postId: this.data.postId
      });
      if (this._unloaded) return;
      if (typeof result.views === 'number') {
        this.setData({
          'post.views': result.views
        });
      }
    } catch (error) {
      console.warn('[detail] update view failed:', error);
    }
  },

  async loadLikeState() {
    try {
      const account = await app.ensureUser();
      if (this._unloaded) return;
      const db = wx.cloud.database();
      const result = await db
        .collection('likes')
        .where({
          postId: this.data.postId,
          openid: account.openid
        })
        .count();

      if (this._unloaded) return;
      this.setData({
        liked: (result.total || 0) > 0
      });
    } catch (error) {
      console.warn('[detail] load like state failed:', error);
    }
  },

  async toggleLike() {
    if (this.data.likeLoading) return;

    this.setData({ likeLoading: true });
    try {
      await app.ensureUser();
      const result = await callFunction('toggleLike', {
        postId: this.data.postId
      });

      const nextData = {
        liked: !!result.liked,
        likeLoading: false
      };
      // 计数回写失败时服务端不返回 likes，保留页面旧计数，避免误显示为 0。
      if (typeof result.likes === 'number') {
        nextData['post.likes'] = result.likes;
      }
      this.setData(nextData);
      wx.showToast({
        title: result.liked ? '已点赞' : '已取消点赞',
        icon: 'none',
        duration: 1200
      });
    } catch (error) {
      this.setData({ likeLoading: false });
      showError(error, '点赞操作失败');
    }
  },

  onCoverError() {
    this.setData({ coverBroken: true });
  },

  goCategory() {
    if (!this.data.post) return;
    wx.navigateTo({
      url:
        '/pages/category/category?category=' +
        encodeURIComponent(this.data.post.category)
    });
  },

  goHome() {
    wx.switchTab({
      url: '/pages/index/index'
    });
  },

  onShareAppMessage() {
    const post = this.data.post;
    if (!post || !this.data.postId) {
      return {
        title: '云笺 · 把日子写成文章',
        path: '/pages/index/index',
        imageUrl: '/images/share-cover.png'
      };
    }
    return {
      title: post.title,
      path: '/pages/detail/detail?id=' + encodeURIComponent(this.data.postId),
      imageUrl: '/images/share-cover.png'
    };
  }
});