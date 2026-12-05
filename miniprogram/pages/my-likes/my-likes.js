const app = getApp();
const config = require('../../config/index');
const { fetchMyLikes } = require('../../utils/post-query');
const { showError } = require('../../utils/cloud');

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

      const result = await fetchMyLikes({
        openid: account.openid,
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
      console.error('[my-likes] load failed:', error);
      this.setData({
        loading: false,
        error: '点赞记录加载失败，请检查云数据库安全规则与集合是否已配置。'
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
      const result = await fetchMyLikes({
        openid: this._openid,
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

  onEmptyAction() {
    if (this.data.hasMore) {
      this.loadMore();
    } else {
      this.goHome();
    }
  },

  goHome() {
    wx.switchTab({
      url: '/pages/index/index'
    });
  }
});