Component({
  data: {
    coverBroken: false
  },

  properties: {
    post: {
      type: Object,
      value: {}
    },
    manage: {
      type: Boolean,
      value: false
    }
  },

  observers: {
    'post.cover': function () {
      if (this.data.coverBroken) {
        this.setData({ coverBroken: false });
      }
    },
    'post.coverUrl': function (value) {
      if (value && this.data.coverBroken) {
        this.setData({ coverBroken: false });
      }
    }
  },

  methods: {
    onCoverError() {
      if (!this.data.coverBroken) {
        this.setData({ coverBroken: true });
      }
    },

    onTap() {
      const id = this.data.post && this.data.post._id;
      if (!id) return;
      wx.navigateTo({
        url: '/pages/detail/detail?id=' + encodeURIComponent(id)
      });
    },

    onEdit() {
      const id = this.data.post && this.data.post._id;
      if (!id) return;
      this.triggerEvent('edit', { id: id });
    },

    onDelete() {
      const id = this.data.post && this.data.post._id;
      if (!id) return;
      this.triggerEvent('delete', { id: id });
    }
  }
});