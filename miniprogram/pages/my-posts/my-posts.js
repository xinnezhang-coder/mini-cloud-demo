const app = getApp();
const config = require('../../config/index');
const { fetchPosts } = require('../../utils/post-query');
const { callFunction, showError } = require('../../utils/cloud');

Page({
  data: {
    posts: [],
    total: 0,
    page: 0,
    pageSize: config.pageSize,
    loading: true,
    loadingMore: false,
    hasMore: true,
    error: '',
    deletingId: '',
    skeletonList: [1, 2]
  },

  onShow() {
    this.loadFirstPage();
  },

  onPullDownRefresh() {
    this.loadFirstPage().then(function () {
      wx.stopPullDownRefresh();
    });
  },

  onReachBottom() {
    this.loadMore();
  },

  async loadFirstPage() {
    const requestId = (this._requestId || 0) + 1;
    this._requestId = requestId;

    this.setData({
      loading: true,
      loadingMore: false,
      error: '',
      page: 0,
      hasMore: true
    });

    try {
      const account = await app.ensureUser();
      this._openid = account.openid;

      const result = await fetchPosts({
        authorId: account.openid,
        page: 0,
        pageSize: this.data.pageSize
      });

      if (requestId !== this._requestId) return;

      this.setData({
        posts: result.list,
        total: result.total,
        page: 0,
        hasMore: result.hasMore,
        loading: false
      });
    } catch (error) {
      if (requestId !== this._requestId) return;
      console.error('[my-posts] load failed:', error);
      this.setData({
        loading: false,
        error: '我的文章加载失败，请检查云环境和数据库配置。'
      });
      showError(error, '加载失败');
    }
  },

  async loadMore() {
    if (this.data.loading || this.data.loadingMore || !this.data.hasMore) return;
    if (!this._openid) return;

    const requestId = this._requestId;
    const nextPage = this.data.page + 1;
    this.setData({ loadingMore: true });

    try {
      const result = await fetchPosts({
        authorId: this._openid,
        page: nextPage,
        pageSize: this.data.pageSize
      });

      if (requestId !== this._requestId) {
        this.setData({ loadingMore: false });
        return;
      }

      this.setData({
        posts: this.data.posts.concat(result.list),
        total: result.total,
        page: nextPage,
        hasMore: result.hasMore,
        loadingMore: false
      });
    } catch (error) {
      if (requestId !== this._requestId) {
        this.setData({ loadingMore: false });
        return;
      }
      this.setData({ loadingMore: false });
      showError(error, '加载更多失败');
    }
  },

  onRetry() {
    this.loadFirstPage();
  },

  onEdit(event) {
    const id = event.detail && event.detail.id;
    if (!id) return;
    wx.navigateTo({
      url: '/pages/edit/edit?id=' + encodeURIComponent(id)
    });
  },

  onDelete(event) {
    if (this.data.deletingId) return;

    const id = event.detail && event.detail.id;
    if (!id) return;

    const post = this.data.posts.find(function (item) {
      return item._id === id;
    });
    const title = (post && post.title) || '这篇文章';

    const page = this;
    wx.showModal({
      title: '删除文章',
      content: '确定删除《' + title + '》吗？删除后无法恢复，关联点赞也会被清理。',
      confirmText: '删除',
      confirmColor: '#BD554B',
      cancelText: '取消',
      success(result) {
        if (!result.confirm) return;
        page.performDelete(id);
      }
    });
  },

  async performDelete(id) {
    if (this.data.deletingId) return;

    this.setData({ deletingId: id });
    wx.showLoading({ title: '删除中', mask: true });

    try {
      await callFunction('deletePost', { postId: id });
      app.markHomeRefresh();
      await this.loadFirstPage();
      this.setData({ deletingId: '' });
      wx.hideLoading();
      wx.showToast({
        title: '文章已删除',
        icon: 'success',
        duration: 1200
      });
    } catch (error) {
      wx.hideLoading();
      this.setData({ deletingId: '' });
      showError(error, '删除失败，请稍后重试');
    }
  },

  goPublish() {
    wx.switchTab({
      url: '/pages/publish/publish'
    });
  }
});