const app = getApp();
const config = require('../../config/index');
const { CATEGORIES, CATEGORY_NAMES, DEFAULT_CATEGORY } = require('../../utils/constants');
const { callFunction, uploadImage, deleteFiles, showError } = require('../../utils/cloud');
const { charLength } = require('../../utils/format');

function cleanTitle(value) {
  return String(value || '')
    .replace(/[\u0000-\u001f\u007f]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

Page({
  data: {
    categories: CATEGORIES,
    limits: config.limits,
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
    submitting: false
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
          coverTempPath: file.tempFilePath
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
      coverTempPath: ''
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

  resetForm() {
    this.setData({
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
      submitting: false
    });
  },

  async onPublish() {
    if (this.data.submitting) return;

    const validationMessage = this.validate();
    if (validationMessage) {
      wx.showToast({
        title: validationMessage,
        icon: 'none',
        duration: 2200
      });
      return;
    }

    if (!app.globalData.cloudReady) {
      wx.showModal({
        title: '云开发未初始化',
        content: '请先在 miniprogram/config/index.js 中填写云环境 ID，并确认已开通云开发。',
        showCancel: false
      });
      return;
    }

    this.setData({ submitting: true });
    wx.showLoading({ title: '发布中', mask: true });

    let coverFileID = '';
    let uploadedNewCover = false;

    try {
      const account = await app.ensureUser();

      if (this.data.coverTempPath) {
        coverFileID = await uploadImage(
          this.data.coverTempPath,
          'covers',
          account.openid
        );
        uploadedNewCover = true;
      }

      const result = await callFunction('publishPost', {
        title: cleanTitle(this.data.form.title),
        content: String(this.data.form.content || '').trim(),
        category: this.data.form.category,
        summary: String(this.data.form.summary || '').trim(),
        cover: coverFileID
      });

      if (!result.postId) {
        throw new Error('发布结果异常，请稍后重试。');
      }

      app.markHomeRefresh();
      this.resetForm();

      wx.hideLoading();
      wx.showToast({
        title: '发布成功',
        icon: 'success',
        duration: 900
      });

      setTimeout(function () {
        wx.switchTab({
          url: '/pages/index/index'
        });
      }, 600);
    } catch (error) {
      // 仅业务校验失败时清理刚上传的封面；网络超时等不确定结果不删除，
      // 避免云函数其实已写入文章而封面被误删。
      if (uploadedNewCover && coverFileID && error && error.isBusiness) {
        deleteFiles([coverFileID]);
      }
      wx.hideLoading();
      this.setData({ submitting: false });
      showError(error, '发布失败，请稍后重试');
    }
  }
});