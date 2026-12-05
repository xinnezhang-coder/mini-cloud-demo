Component({
  properties: {
    title: {
      type: String,
      value: '这里还什么都没有'
    },
    description: {
      type: String,
      value: '去记录一段值得留下的文字吧。'
    },
    actionText: {
      type: String,
      value: '去看看'
    },
    showAction: {
      type: Boolean,
      value: false
    }
  },

  methods: {
    onAction() {
      this.triggerEvent('action');
    }
  }
});