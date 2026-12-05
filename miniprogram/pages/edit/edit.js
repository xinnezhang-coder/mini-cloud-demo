const app = getApp();
const config = require('../../config/index');
const { CATEGORIES, CATEGORY_NAMES, DEFAULT_CATEGORY } = require('../../utils/constants');
const { callFunction, uploadImage, deleteFiles, showError } = require('../../utils/cloud');
const { formatDateTime, charLength } = require('../../utils/format');

function cleanTitle(value) {
  return String(value || '')
    .replace(/[\u0000-\u001f\u007f]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function backToPrevious() {
  const pages = getCurrentPages();
  if (pages.length > 1) {
    wx.navigateBack();
  } else {
    wx.redirectTo({
      url: '/pages/my-posts/my-posts'
    });
  }
}

Page({
  data: {
    categories: CATEGORIES,
    limits: config.limits,
    postId: '',
    form: {
      title: '',
      content: '',
      category: DEFAULT_CATEGORY,
      summary: ''
    },
    titleCount: 0,
    contentCount: 0,
    summaryCount: 0,
    coverPreview: '',
    coverTempPath: '',
    coverRemoved: false,
    originalCover: '',
    publishedText: '',
    loading: true,
    error: '',
    submitting: false,
    deleting: false
  },

  onUnload() {
    this._leaving = true;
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
        error: '缺少文章 ID，无法编辑。'
      });
      return;
    }

    this.setData({ postId: postId });
    this.loadPost();
  },

  async loadPost() {
    this.setData({ loading: true, error: '' });

    try {
      const account = await app.ensureUser();
      const db = wx.cloud.database();
      const result = await db.collection('posts').doc(this.data.postId).get();
      const post = result.data;

      if (!post) {
        throw new Error('文章不存在');
      }
      if (post.authorId !== account.openid) {
        this.setData({
          loading: false,
          error: '只能编辑自己发布的文章。'
        });
        wx.showModal({
          title: '没有编辑权限',
          content: '这篇文章不属于当前微信用户，无法编辑。',
          showCancel: false,
          success: backToPrevious
        });
        return;
      }

      const title = post.title || '';
      const content = post.content || '';
      const summary = post.summary || '';

      this.setData({
        loading: false,
        form: {
          title: title,
          content: content,
          category: CATEGORY_NAMES.indexOf(post.category) > -1 ? post.category : DEFAULT_CATEGORY,
          summary: summary
        },
        titleCount: charLength(title),
        contentCount: charLength(content),
        summaryCount: charLength(summary),
        originalCover: post.cover || '',
        coverPreview: post.cover || '',
        coverTempPath: '',
        coverRemoved: false,
        publishedText: '发布于 ' + formatDateTime(post.createTime || post.updateTime)
      });
    } catch (error) {
      console.error('[edit] load failed:', error);
      this.setData({
        loading: false,
        error: '文章加载失败，可能已被删除，或云数据库尚未正确配置。'
      });
    }
  },

  onRetry() {
    this.loadPost();
  },

  onTitleInput(event) {
    const value = event.detail.value;
    this.setData({
      'form.title': value,
      titleCount: charLength(value)
    });
  },

  onContentInput(event) {
    const value = event.detail.value;
    this.setData({
      'form.content': value,
      contentCount: charLength(value)
    });
  },

  onSummaryInput(event) {
    const value = event.detail.value;
    this.setData({
      'form.summary': value,
      summaryCount: charLength(value)
    });
  },

  onCategoryTap(event) {
    const category = event.currentTarget.dataset.category;
    if (CATEGORY_NAMES.indexOf(category) === -1) return;
    this.setData({
      'form.category': category
    });
  },

  onAiTitle(event) {
    const title = String((event.detail && event.detail.title) || '').trim();
    if (!title) return;
    this.setData({
      'form.title': title,
      titleCount: charLength(title)
    });
  },

  onAiSummary(event) {
    const summary = String((event.detail && event.detail.summary) || '').trim();
    if (!summary) return;
    this.setData({
      'form.summary': summary,
      summaryCount: charLength(summary)
    });
  },

  onAiContent(event) {
    const content = String((event.detail && event.detail.content) || '');
    if (!content) return;
    this.setData({
      'form.content': content,
      contentCount: charLength(content)
    });
  },

  chooseCover() {
    const page = this;
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      sizeType: ['compressed'],
      success(result) {
        const file = result.tempFiles && result.tempFiles[0];
        if (!file || !file.tempFilePath) return;

        if (file.size && file.size > config.limits.coverSize) {
          wx.showToast({
            title: '请选择 5MB 以内的图片',
            icon: 'none'
          });
          return;
        }

        page.setData({
          coverPreview: file.tempFilePath,
          coverTempPath: file.tempFilePath,
          coverRemoved: false
        });
      },
      fail(error) {
        if (error && String(error.errMsg || '').indexOf('cancel') > -1) return;
        showError(error, '选择图片失败');
      }
    });
  },

  removeCover() {
    this.setData({
      coverPreview: '',
      coverTempPath: '',
      coverRemoved: true
    });
  },

  validate() {
    const title = cleanTitle(this.data.form.title);
    const content = String(this.data.form.content || '').trim();
    const category = this.data.form.category;
    const summary = String(this.data.form.summary || '').trim();

    if (!title) return '请填写文章标题';
    if (charLength(title) > config.limits.title) return '文章标题不能超过 60 个字符';
    if (!content) return '请填写文章正文';
    if (charLength(content) > config.limits.content) return '文章正文不能超过 20000 个字符';
    if (CATEGORY_NAMES.indexOf(category) === -1) return '请选择文章分类';
    if (charLength(summary) > config.limits.summary) return '摘要不能超过 120 个字符';
    return '';
  },

  async onSave() {
    if (this.data.submitting || this.data.deleting) return;

    const validationMessage = this.validate();
    if (validationMessage) {
      wx.showToast({
        title: validationMessage,
        icon: 'none',
        duration: 2200
      });
      return;
    }

    this.setData({ submitting: true });
    wx.showLoading({ title: '保存中', mask: true });

    let uploadedCover = '';
    try {
      const account = await app.ensureUser();
      let cover = this.data.originalCover;
      if (this.data.coverRemoved) {
        cover = '';
      }
      if (this.data.coverTempPath) {
        cover = await uploadImage(
          this.data.coverTempPath,
          'covers',
          account.openid
        );
        uploadedCover = cover;
      }

      await callFunction('updatePost', {
        postId: this.data.postId,
        title: cleanTitle(this.data.form.title),
        content: String(this.data.form.content || '').trim(),
        category: this.data.form.category,
        summary: String(this.data.form.summary || '').trim(),
        cover: cover
      });

      app.markHomeRefresh();
      wx.hideLoading();
      wx.showToast({
        title: '保存成功',
        icon: 'success',
        duration: 900
      });

      const page = this;
      setTimeout(function () {
        page.goBack();
      }, 650);
    } catch (error) {
      if (uploadedCover && error && error.isBusiness) {
        deleteFiles([uploadedCover]);
      }
      wx.hideLoading();
      this.setData({ submitting: false });
      showError(error, '保存失败，请稍后重试');
    }
  },

  onDelete() {
    if (this.data.deleting || this.data.submitting) return;
    const title = this.data.form.title || '这篇文章';

    const page = this;
    wx.showModal({
      title: '删除文章',
      content: '确定删除《' + title + '》吗？文章和关联点赞都会被移除，且无法恢复。',
      confirmText: '删除',
      confirmColor: '#BD554B',
      cancelText: '取消',
      success(result) {
        if (!result.confirm) return;

        page.setData({ deleting: true });
        wx.showLoading({ title: '删除中', mask: true });

        callFunction('deletePost', { postId: page.data.postId })
          .then(function () {
            app.markHomeRefresh();
            wx.hideLoading();
            wx.showToast({
              title: '已删除',
              icon: 'success',
              duration: 900
            });
            setTimeout(function () {
              page.goBack();
            }, 650);
          })
          .catch(function (error) {
            wx.hideLoading();
            page.setData({ deleting: false });
            showError(error, '删除失败，请稍后重试');
          });
      }
    });
  },

  goBack() {
    if (this._leaving) return;
    this._leaving = true;
    backToPrevious();
  }
});