# -*- coding: utf-8 -*-
r"""Generate the complete course-design report DOCX from the school template.

The report text is based on the actual project in D:\Wechat_BlogProject.
Run this script with the bundled Python, then use Word COM to update the TOC
and export the PDF (see the final build commands in README).
"""
import os
from report_tools import ReportTools, INK, TEAL_DARK, GRAY

BASE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = r"D:\WeChat_files\xwechat_files\wxid_wg271x37o6qw22_8b51\msg\file\2026-11\人工智能学院课程设计统一模板.docx"
OUT_DOCX = os.path.join(BASE, "课程设计报告.docx")
IMAGES = os.path.join(BASE, "images")
SCREENS = os.path.join(IMAGES, "screens")

FIG_ARCH = os.path.join(IMAGES, "系统架构图.png")
FIG_MODULE = os.path.join(IMAGES, "功能模块图.png")
FIG_ER = os.path.join(IMAGES, "数据库ER图.png")
FIG_FLOW = os.path.join(IMAGES, "业务流程图.png")
FIG_SEQ = os.path.join(IMAGES, "云开发时序图.png")
FIG_TEST = os.path.join(IMAGES, "系统测试流程图.png")

SHOT_HOME = os.path.join(SCREENS, "fig-home-top.png")
SHOT_HOME_LIST = os.path.join(SCREENS, "fig-home-list.png")
SHOT_DETAIL = os.path.join(SCREENS, "fig-detail.png")
SHOT_PUBLISH = os.path.join(SCREENS, "fig-publish.png")
SHOT_USER = os.path.join(SCREENS, "fig-user.png")


def build():
    t = ReportTools(TEMPLATE)
    t.setup_styles()
    t.fill_cover()
    t.trim_after_cover()
    t.compact_cover(2)
    t.add_toc()
    t.add_body_section()
    t.configure_sections()
    t.enable_update_fields()
    t.set_properties()

    # ==================================================================
    # 第一章
    # ==================================================================
    t.h1("第一章  引言", page_break=False)

    t.h2("1.1  项目开发背景")
    t.p("随着移动互联网和碎片化阅读的普及，个人博客逐渐从传统网站转向更适合日常访问的移动端。微信小程序无需安装、打开即用，并可以通过微信账号完成身份识别，适合作为个人文章发布与阅读的轻量入口。传统博客通常需要自行购买服务器、部署数据库和维护域名，对课程设计而言成本较高；微信云开发把数据库、云函数和云存储集成在同一个环境中，开发者可以在不单独搭建后端服务器的情况下完成数据持久化和业务逻辑。")
    t.p("本项目的研究对象是一个课程设计规模的个人博客系统。系统面向个人记录和课程展示场景，既要求作者可以发布、编辑和删除文章，也要求其他微信用户可以浏览文章、查看分类和点赞。与只做静态页面的示例不同，本项目把文章、用户和点赞都保存到云数据库中，通过云函数完成写操作和权限校验，并通过云存储保存封面图片，从而构成一套可以真实运行的小型应用。")

    t.h2("1.2  项目开发目的与意义")
    t.p("本项目首先是一次微信小程序原生开发训练。页面使用 WXML 描述结构，WXSS 完成样式，JavaScript 处理页面生命周期、事件和异步请求，JSON 负责页面与全局配置[10]。与直接套用跨端框架不同，原生开发能够让开发者直接理解小程序的组件模型、数据绑定、页面路由、TabBar 和云开发 API 的关系。")
    t.p("其次，本项目重点练习云开发的服务端思维。文章发布、修改、删除、点赞和浏览量更新都涉及数据写入，不能只依赖客户端；云函数需要从调用上下文取得真实 OPENID，并校验文章作者。通过将写操作集中到云函数，可以在课程设计中较完整地体现“客户端只负责交互，服务端负责鉴权和数据一致性”的基本思想。")
    t.p("最后，本项目具有实际展示价值。系统采用简洁的卡片式阅读界面，提供文章分类、个人中心、我的文章和我的点赞等功能。项目完成后，作者可以在微信中记录学习与生活内容，也可以把系统作为课程设计答辩时的可运行成果。")

    t.h2("1.3  相关技术发展与应用现状")
    t.p("微信小程序自发布以来，形成了以 WXML、WXSS、JavaScript 和 JSON 为核心的原生开发方式，并提供了丰富的内置组件与 API[1]。小程序运行在微信客户端内，用户通过微信账号进入，适合与社交关系链结合。与普通 H5 页面相比，小程序在页面路由、授权、云能力和原生组件方面有更完整的封装，但也要求开发者遵循其基础库版本、组件属性和域名规范。")
    t.p("云开发（CloudBase）是微信提供的一体化后端能力，包含云数据库、云函数、云存储和用户身份等模块[2]。云数据库是文档型数据库，以集合和文档组织数据，适合字段相对灵活、读写模式清晰的业务；云函数运行在云端，可以通过 cloud.getWXContext() 取得调用者的 OPENID；云存储用于保存图片等文件，文件通过 fileID 在数据库和页面之间传递。与自建服务器相比，云开发减少了服务器运维工作，但并没有取消权限设计：数据库安全规则、云函数校验和存储权限仍然需要开发者认真配置。")
    t.p("从应用现状看，博客类小程序通常包含文章列表、详情阅读、发布编辑、分类、点赞和个人中心等功能。真正决定系统能否稳定运行的，不只是页面是否美观，还包括作者身份是否可信、写操作是否集中在服务端、图片是否能被其他用户读取、异常状态是否有明确反馈。本项目在实现基本博客功能的同时，也对跨用户封面读取和云存储权限进行了专门排查，这些内容将在第三章和第四章中说明。")

    t.h2("1.4  项目主要研究内容")
    t.p("本项目围绕“基于微信小程序云开发的个人博客系统”展开，主要研究内容包括：")
    t.bullet("分析博客系统的使用角色和功能需求，确定首页、详情、发布、编辑、分类、个人中心、我的文章和我的点赞八个页面。", 1)
    t.bullet("设计小程序前端结构、页面路由、TabBar、公共组件和全局样式，使用原生 WXML、WXSS 和 JavaScript 实现交互。", 2)
    t.bullet("设计 posts、users、likes 三个云数据库集合，明确字段、关联关系、索引和安全规则。", 3)
    t.bullet("使用六个业务云函数和封面签名云函数完成发布、修改、删除、点赞、浏览量和跨用户封面地址生成。", 4)
    t.bullet("对文章发布、权限校验、图片上传、点赞计数和跨用户封面读取进行测试，并记录可复核的测试结果。", 5)

    t.h2("1.5  本报告组织结构")
    t.p("本报告共五章，另附待补充信息清单。第一章介绍项目背景、目的、相关技术和研究内容；第二章进行需求分析与概要设计，给出系统架构、功能模块、业务流程、数据库和云环境设计；第三章按照页面和云函数展开详细设计，说明关键代码与实现思路；第四章说明测试环境、测试用例、测试结果和项目总结；第五章列出参考文献；附录A列出仍需学生补充的信息和截图清单。")

    # ==================================================================
    # 第二章
    # ==================================================================
    t.table_no = 0
    t.figure_no = 0
    t.h1("第二章  概要设计")

    t.h2("2.1  系统需求分析")
    t.h3("2.1.1  功能需求分析")
    t.p("系统面向个人博客的发布与阅读场景。浏览者进入首页后可以查看按发布时间倒序排列的文章，按四个预设分类筛选，点击卡片进入详情；作者在登录后可以发布文章、上传封面、编辑和删除自己的文章，并在个人中心维护昵称和头像。所有用户都通过微信云开发自动获得 OPENID，不需要额外的账号密码体系。根据项目实际实现，角色和主要需求如表2-1所示。")
    t.add_table(2, "用户角色与主要需求", ["角色", "使用前提", "主要需求"], [
        ["浏览者", "微信用户进入小程序", "浏览文章列表、筛选分类、阅读详情、点赞和取消点赞"],
        ["作者", "微信云开发识别 OPENID", "发布带封面的文章、编辑或删除自己的文章"],
        ["个人中心用户", "已完成用户资料初始化", "查看我的文章、我的点赞，修改昵称和头像"],
    ], [1.0, 1.55, 2.9], font_size=8.5)

    t.h3("2.1.2  非功能需求分析")
    t.p("除功能之外，系统还需要满足若干非功能要求。第一是可理解性：页面层级应清晰，列表、详情、表单和个人中心之间通过 TabBar 与页面跳转形成稳定路径。第二是安全性：客户端不能直接写文章集合，用户不能修改或删除他人文章，云存储不能允许普通客户端删除他人文件。第三是数据一致性：点赞数应由 likes 集合重新统计，浏览量应使用原子自增，作者字段必须由服务端写入。第四是可用性：加载、空数据、图片缺失和云函数失败都应有可见提示，不能出现白屏或长时间无响应。第五是可维护性：分类、长度限制、云环境 ID 等配置集中管理，页面查询与展示格式化逻辑复用工具函数。第六是兼容性：页面使用 rpx、弹性布局和安全区处理，适配常见手机宽度。")
    t.p("需求分析和测试设计遵循软件工程的基本过程[9]。需要说明的是，本课程设计以功能完整和权限正确为主要目标，没有把高并发、海量数据和复杂推荐作为研究内容；报告不对未测得的吞吐量、响应时间等指标作结论。")

    t.h2("2.2  系统总体架构设计")
    t.p("系统采用“微信小程序客户端 + 微信云开发”的两端结构。客户端负责页面渲染、表单输入、分页控制和图片选择；云函数负责需要可信身份的写操作；云数据库保存文章、用户和点赞文档；云存储保存封面和头像文件；OPENID 是贯穿各层的用户身份。系统总体架构如图2-1所示。")
    t.figure(FIG_ARCH, 2, "系统总体架构", width=5.45)
    t.p("如图2-1所示，用户层是不同微信账号和小程序客户端；表现层由八个页面和两个公共组件构成；云服务层包含云函数、云数据库、云存储以及 OPENID 与安全规则；数据层是三个文档集合和云文件。客户端在 app.js 中显式指定 cloud1 环境，随后页面通过 wx.cloud.database() 读取文章，通过 wx.cloud.callFunction() 调用云函数，通过 wx.cloud.uploadFile() 上传封面。云函数使用 cloud.DYNAMIC_CURRENT_ENV，部署在哪个环境就使用哪个环境，避免在函数代码中重复写环境 ID[2][3]。")
    t.p("在数据流向上，首页与分类页主要进行只读查询；发布、编辑、删除和点赞则通过云函数写入。图片流程分为两段：上传阶段由客户端把本地图片上传到 covers/<openid>/ 路径并取得 fileID，业务阶段把 fileID 保存到 posts.cover；读取阶段由前端调用 getCoverUrls 云函数生成临时地址，页面再交给 image 组件显示。该设计把“文件保存”和“文章数据保存”分开，既便于处理上传失败，也便于后续清理被替换的旧封面。")

    t.h2("2.3  系统功能模块设计")
    t.p("按照页面和业务职责，系统可以划分为首页、文章阅读、发布管理、分类模块和个人中心五个功能模块，功能模块结构如图2-2所示。八个页面分别承担不同的入口和操作，公共组件负责复用文章卡片与空状态。")
    t.figure(FIG_MODULE, 2, "系统功能模块结构", width=5.45)
    t.p("各页面的路由和职责如表2-2所示。页面注册在 app.json 的 pages 中，首页、发布和个人中心作为 TabBar 三个主入口；详情、编辑、分类、我的文章和我的点赞通过 navigateTo 进入。")
    t.add_table(2, "页面结构与主要职责", ["页面", "路由", "主要职责"], [
        ["首页", "pages/index/index", "文章倒序列表、分类筛选、下拉刷新、触底分页"],
        ["文章详情", "pages/detail/detail", "文章阅读、浏览量、点赞、分类跳转和分享"],
        ["发布", "pages/publish/publish", "标题/正文/分类/摘要输入、封面选择与上传、发布"],
        ["编辑", "pages/edit/edit", "回填文章、作者校验、替换或移除封面、保存和删除"],
        ["分类", "pages/category/category", "按四个分类查询文章并分页展示"],
        ["个人中心", "pages/user/user", "用户资料、文章/点赞统计、资料编辑和功能入口"],
        ["我的文章", "pages/my-posts/my-posts", "当前用户文章的管理列表、编辑和删除"],
        ["我的点赞", "pages/my-likes/my-likes", "当前用户点赞文章列表"],
    ], [0.85, 1.55, 3.05], font_size=8.2)

    t.h2("2.4  系统业务流程设计")
    t.p("文章发布是系统中最能体现前端、云存储、云函数和云数据库协作的流程。用户填写标题、正文、分类和摘要，选择本地封面后点击发布；前端先进行必填与长度校验，然后上传封面并取得 fileID，再调用 publishPost 云函数；云函数从上下文取得 OPENID，校验字段，在 users 集合中读取作者昵称，最后把文章写入 posts 并返回 postId。发布流程如图2-3所示。")
    t.figure(FIG_FLOW, 2, "文章发布业务流程", width=5.3)
    t.p("如图2-3所示，前端校验失败时只提示错误并保留表单，不产生数据库记录；云函数校验失败时返回明确的业务错误码；上传封面失败时不会调用发布云函数。发布成功后前端清空表单并切换回首页，同时通知首页刷新。点赞和浏览量是另外两个写流程：点赞由 toggleLike 根据固定 _id 判断新增或删除，再重新统计 likes 数量并回写 posts.likes；浏览量由 updateView 使用 db.command.inc(1) 原子递增。")

    t.h2("2.5  云数据库设计")
    t.p("云数据库使用三个集合：posts 保存文章，users 保存用户资料，likes 保存点赞关系。三个集合都是文档型集合，不是传统关系型数据库中的表；一条记录是一个文档，字段可以在不同文档中扩展，但本系统仍通过云函数控制字段的完整性和取值范围[4][8]。三个集合的关联关系如图2-4所示。")
    t.figure(FIG_ER, 2, "云数据库 E-R 关系", width=5.45)
    t.p("三个集合的字段定义分别如表2-3、表2-4和表2-5所示。posts 通过 authorId 保存作者 OPENID，users 通过 openid 标识用户，likes 通过 postId 和 openid 把用户与文章关联。users.openid 到 posts.authorId 是一对多关系，users.openid 到 likes.openid 是一对多关系，posts._id 到 likes.postId 也是一对多关系。为了减少前端对用户表的额外读取，posts 同时保存 authorName 作为作者昵称快照；当用户在个人中心修改昵称时，getUserInfo 云函数会尝试同步更新该作者历史文章的 authorName。")
    t.add_table(2, "posts 文章集合字段", ["字段", "类型", "说明"], [
        ["_id", "string", "文档主键，由云数据库生成"],
        ["title", "string", "标题，服务端限制 1—60 字符"],
        ["content", "string", "正文，保留换行，限制 1—20000 字符"],
        ["cover", "string", "封面云文件 fileID；可为空"],
        ["category", "string", "技术学习、生活随笔、学习笔记、其他"],
        ["summary", "string", "摘要，最长 120 字符；为空时由服务端截取正文"],
        ["authorId", "string", "作者 OPENID，由云函数写入"],
        ["authorName", "string", "发布时的作者昵称快照"],
        ["createTime", "date", "服务端时间，列表按此倒序"],
        ["updateTime", "date", "服务端时间，编辑时更新"],
        ["likes", "number", "点赞数，由 toggleLike 重新统计"],
        ["views", "number", "浏览量，由 updateView 原子递增"],
    ], [1.05, 1.0, 3.4], font_size=8.5)

    t.add_table(2, "users 用户集合字段", ["字段", "类型", "说明"], [
        ["_id", "string", "MD5(openid) 的 32 个十六进制字符，保证一人一条"],
        ["openid", "string", "云函数上下文中的可信 OPENID，业务查询字段"],
        ["_openid", "string", "平台字段；云函数创建时尽力写入，不作为权限依据"],
        ["nickname", "string", "昵称，默认“微信用户”，1—20 字符"],
        ["avatarUrl", "string", "头像 fileID 或 HTTPS 地址，可为空"],
        ["createTime", "date", "首次初始化时间"],
        ["updateTime", "date", "资料更新时间"],
    ], [1.05, 1.0, 3.4], font_size=8.5)

    t.add_table(2, "likes 点赞集合字段", ["字段", "类型", "说明"], [
        ["_id", "string", "MD5(postId + \"|\" + openid)，固定 32 个十六进制字符"],
        ["postId", "string", "被点赞文章 _id"],
        ["openid", "string", "点赞用户 OPENID，由云函数写入"],
        ["_openid", "string", "平台字段；尽力写入，不依赖它做查询"],
        ["createTime", "date", "点赞时间"],
    ], [1.05, 1.0, 3.4], font_size=8.5)
    t.p("在索引方面，posts 建立 createTime 降序、category+createTime、authorId+createTime 三类索引；users.openid 建立唯一索引；likes 建立 postId、openid+createTime 以及 postId+openid 唯一索引，共 7 个业务索引。唯一索引和固定 _id 共同保证同一用户不会对同一文章重复点赞。")

    t.h2("2.6  云开发环境设计")
    t.p("项目使用 cloud1 云环境，环境 ID 为 cloud1-d1gz7r2sjf72be78e，AppID 为 wx925c6566c681d247。app.js 在 onLaunch 中调用 wx.cloud.init({ env: config.cloudEnvId, traceUser: true })，其中 config.cloudEnvId 明确保存环境 ID，避免开发者工具切换默认环境后连到其他资源；云函数统一使用 cloud.DYNAMIC_CURRENT_ENV，保证部署到 cloud1 时访问同一环境的数据库和存储。云环境的主要配置如表2-6所示。")
    t.add_table(2, "cloud1 云环境配置", ["配置项", "实际值", "作用"], [
        ["云环境名称", "cloud1", "开发者工具与云端资源所在环境"],
        ["环境 ID", "cloud1-d1gz7r2sjf72be78e", "客户端 init 与云函数运行环境"],
        ["AppID", "wx925c6566c681d247", "小程序身份，云开发鉴权的前提"],
        ["数据库集合", "posts、users、likes", "文章、用户和点赞文档"],
        ["云函数", "7 个（6 个业务 + getCoverUrls）", "写操作、权限校验和封面签名"],
        ["运行时", "Nodejs16.13", "云端函数运行环境"],
    ], [1.35, 2.15, 1.95], font_size=8.5)
    t.p("数据库安全规则采用客户端只读、写操作全部经过云函数的策略。云存储的 ACL 当前为 PRIVATE，修改为 READONLY 的请求被当前套餐以 FreePackageDenied 拒绝，因此系统使用 getCoverUrls 云函数为公开文章封面生成临时 HTTPS 地址；这部分属于本项目的实际运行状态，不是假设配置。")

    # ==================================================================
    # 第三章
    # ==================================================================
    t.table_no = 0
    t.figure_no = 0
    t.h1("第三章  详细设计")

    t.h2("3.1  微信小程序前端设计")
    t.p("项目前端位于 miniprogram 目录，入口文件包括 app.js、app.json、app.wxss 和 sitemap.json；config 保存云环境 ID 与长度限制；utils 提供云调用、时间格式化、文章查询和封面解析；components 提供文章卡片与空状态；pages 下有八个页面。前端目录职责如表3-1所示。")
    t.add_table(3, "前端文件与职责", ["文件/目录", "职责"], [
        ["app.js", "初始化云开发、获取/初始化用户、维护首页刷新标记"],
        ["app.json", "注册八个页面、TabBar、窗口样式和全局组件"],
        ["app.wxss", "全局颜色变量、按钮、表单、加载/错误/空状态基础样式"],
        ["utils/cloud.js", "封装 callFunction、uploadFile、错误提示；上传路径带 ownerKey"],
        ["utils/post-query.js", "文章分页查询、字段投影、我的点赞联查、封面解析"],
        ["utils/cover.js", "调用 getCoverUrls、缓存临时地址、补充派生 coverUrl"],
        ["components/post-card", "首页/分类/我的文章/我的点赞复用的文章卡片"],
        ["components/empty-state", "统一空状态插画与操作按钮"],
    ], [1.55, 3.95], font_size=8.5)
    t.p("前端样式以青绿、米白和留白为主，页面使用统一的最大内容宽度、卡片圆角、细分隔线和安全区适配。页面结构由 WXML 描述，样式由 WXSS 按页面拆分，交互由 JavaScript 的 Page/Component 构造器完成。原生开发方式使页面生命周期、setData 路径和事件绑定都清晰可见，便于课程设计答辩时说明[1][7]。")
    t.p("由于报告编写环境无法自动截取微信开发者工具的完整工作区，图3-1预留项目结构截图位置；项目源代码目录本身完整保留在 D:\\Wechat_BlogProject，可在开发者工具中直接查看。")
    t.figure(None, 3, "微信开发者工具项目结构（待补充）", width=5.45,
             placeholder_note="此处预留真实截图位置\n请在微信开发者工具左侧资源管理器中展开 miniprogram 与 cloudfunctions 后截图\n要求能看到 app.json、pages、components、cloudfunctions 和 7 个云函数目录")

    t.h2("3.2  首页文章展示模块")
    t.p("首页是本系统的主要阅读入口。页面在 onLoad 时调用 loadFirstPage，使用 posts 集合按 createTime 降序查询；onShow 时根据 app.globalData.homeNeedsRefresh 判断是否需要刷新，避免从详情返回时无条件重新拉取。分类 chip 通过 activeCategory 改变查询条件；loadMore 使用 page 和 pageSize 处理触底分页；下拉刷新重新从第 0 页加载。")
    t.p("列表查询使用 field 投影，只取标题、封面、分类、摘要、作者、时间、点赞和浏览量等卡片所需字段，不传正文全文，减少单次查询体积。首页还根据总数显示文章数量，在没有文章时显示空状态，在加载时显示骨架屏，在查询失败时显示错误和重试按钮。首页主视觉和实际文章列表分别如图3-2、图3-3所示。")
    t.figure(SHOT_HOME, 3, "首页主视觉（账号 A）", width=2.45)
    t.figure(SHOT_HOME_LIST, 3, "首页文章列表与跨用户封面（账号 A 查看 B、C 的文章）", width=2.45)
    t.p("图3-3中的账号 A 不是两篇文章的作者，但文章封面已经正常显示。这一效果来自后续章节说明的封面签名机制：存储 ACL 为私有读时，客户端把 cloud:// fileID 交给 getCoverUrls，云函数以管理端权限生成临时 HTTPS 地址，文章卡片再使用 coverUrl 显示。该图也可以作为跨用户封面的运行效果记录。")
    t.code("代码片段 3-1  列表查询与字段投影（utils/post-query.js）", "const LIST_FIELDS = { _id:true, title:true, cover:true, category:true, summary:true,\n  authorId:true, authorName:true, createTime:true, updateTime:true, likes:true, views:true };\nconst listPromise = buildPostsQuery(category, authorId)\n  .orderBy('createTime', 'desc').skip(page * pageSize).limit(pageSize)\n  .field(LIST_FIELDS).get();\nreturn Promise.all([countPromise, listPromise]).then(function (results) {\n  const list = results[1].data.map(decoratePost);\n  return resolveCoverUrls(list).then(function () { return { total: results[0].total, list: list }; });\n});")
    t.p("首页文章卡片由 post-card 组件渲染。组件内部使用统一的封面高度和 aspectFill 裁切，标题和摘要使用两行截断，作者、时间、阅读数和点赞数在底部一行展示。若图片加载失败，组件通过 binderror 切换到分类占位封面，并显示“封面暂时无法加载”，避免出现一块空白区域。")

    t.h2("3.3  博客文章详情模块")
    t.p("详情页通过 options.id 取得文章 _id，直接读取 posts 文档；读取成功后使用 decoratePost 补充分类、作者首字、时间、字数和阅读时长等派生字段，再调用 updateView 云函数增加浏览量。页面同时调用 getCoverUrls 取得封面临时地址；点赞状态通过 likes 集合按 postId 和当前 openid 查询，点赞按钮调用 toggleLike 云函数，成功后使用云函数返回的 liked 和 likes 更新界面。")
    t.figure(SHOT_DETAIL, 3, "文章详情页面（账号 A 查看 B 的文章）", width=2.45)
    t.p("详情页正文采用纯文本存储，使用 text 组件配合 white-space: pre-wrap 保留用户输入的换行，避免引入富文本编辑器和额外的 XSS 风险。页面底部操作栏包含点赞、分享和阅读数；进入详情后浏览量由服务端递增，分享则使用 onShareAppMessage 返回文章标题和详情路径。图3-4显示了其他用户文章的详情，封面和正文能够正常显示。")

    t.h2("3.4  文章发布与编辑模块")
    t.p("文章发布页面如图3-5所示。发布页使用 wx.chooseMedia 选择一张图片，限制 mediaType 为 image、来源为相册或相机、压缩图不超过 5 MB。选择后只保存本地临时路径用于预览，真正点击发布时才调用 uploadImage。uploadImage 将文件上传到 covers/<openid>/<时间戳随机>.<ext>，成功后返回 fileID；发布云函数再把 fileID 写入 posts.cover。这样数据库中永远保存云端 fileID，而不会保存 wxfile:// 临时路径。")
    t.figure(SHOT_PUBLISH, 3, "文章发布页面", width=2.45)
    t.p("发布前会校验标题、正文、分类和摘要长度；标题为空或正文为空时不发起云函数。发布成功后清空表单、标记首页刷新并 switchTab 回首页；失败时保留已填写的表单，仅提示错误。编辑页复用同样的字段和校验逻辑，但加载文章后先比较当前 OPENID 与文章 authorId，不是作者时直接提示并返回；保存时调用 updatePost，允许替换或移除封面，服务端在更新成功后删除当前作者目录下的旧封面。")
    t.code("代码片段 3-2  封面上传路径（utils/cloud.js）", "const safeFolder = folder === 'avatars' ? 'avatars' : 'covers';\nconst cloudPath = safeFolder + '/' + ownerKey + '/' + Date.now() + '-' + random + '.' + ext;\nreturn wx.cloud.uploadFile({ cloudPath: cloudPath, filePath: filePath })\n  .then(function (result) { return result.fileID; });")
    t.p("编辑与删除的权限并不只依赖页面提示。updatePost 和 deletePost 云函数都会先读取文章文档，再比较 current.authorId 与调用上下文 OPENID；不相等时返回 FORBIDDEN。删除时先删除文章，再清理关联 likes 和当前作者目录下的封面文件。前端只负责发起请求和二次确认，不能绕过后端校验。")

    t.h2("3.5  文章分类模块")
    t.p("分类模块包含四个固定分类：技术学习、生活随笔、学习笔记和其他。首页分类 chip 通过 where({ category }) 对文章查询进行筛选；分类页在 query 中接收 category，非法值回退到技术学习，页面顶部显示分类说明和文章数量，列表仍按 createTime 倒序分页。分类名称和匹配关系集中在 utils/constants.js 中，云函数中也保留同一白名单，服务端不信任前端传入的任意分类字符串。")
    t.p("分类页与首页共用 fetchPosts 和 post-card 组件，因此空状态、加载状态、封面解析和分页行为保持一致。分类只改变查询条件，不改变文章文档结构，避免为分类单独复制一套文章数据。")

    t.h2("3.6  用户个人中心模块")
    t.p("个人中心页面如图3-6所示。个人中心在首次进入时会调用 app.ensureUser，云函数 getUserInfo 按 OPENID 查找 users 文档；不存在时创建默认昵称“微信用户”的资料。页面展示头像、昵称、我的文章数和我的点赞数，并提供编辑资料、我的文章、我的点赞和分类浏览入口。用户头像通过 open-type=\"chooseAvatar\" 选择，昵称通过 input type=\"nickname\" 修改；保存时先上传头像到 avatars/<openid>/，再调用 getUserInfo 的 update 动作。")
    t.figure(SHOT_USER, 3, "个人中心页面", width=2.45)
    t.p("用户资料更新只允许修改自己的 users 文档；云函数从上下文取得 openid，不接受前端传入的用户身份。昵称修改成功后，云函数会尝试批量更新该作者历史文章的 authorName，使列表中的作者名保持一致。用户页的文章数和点赞数分别通过 posts.authorId 与 likes.openid 查询，点赞查询受安全规则限制，只能读取自己的记录。")

    t.h2("3.7  点赞与浏览量统计模块")
    t.p("点赞模块要同时解决“是否已点赞”和“点赞数是否正确”两个问题。系统为每个“文章 + 用户”组合生成固定 _id：MD5(postId + \"|\" + openid)。toggleLike 先按固定 _id 查找 likes 文档：存在则删除，不存在则新增；操作完成后重新统计该文章在 likes 集合中的数量，并写回 posts.likes。这样即使取消点赞，也不会出现简单的 -1 造成负数或计数漂移。")
    t.code("代码片段 3-3  点赞计数重算（cloudfunctions/toggleLike/index.js）", "function stableLikeId(postId, openid) {\n  return crypto.createHash('md5').update(postId + '|' + openid).digest('hex');\n}\n// 已赞则 remove，未赞则 add；最后按 postId 重新 count\nconst countResult = await likes.where({ postId: postId }).count();\nawait posts.doc(postId).update({ data: { likes: countResult.total } });")
    t.p("浏览量使用 updateView 云函数中的 db.command.inc(1) 原子递增，客户端安全规则禁止直接写 posts，因此不能从前端随意修改 views。点赞和浏览量都需要 OPENID 才能调用；浏览量与具体用户无关，但仍通过云函数执行，以保证写操作集中在服务端。")
    t.p("点赞状态的读取由详情页按 postId 和 openid 查询 likes 完成；安全规则为 doc.openid == auth.openid，查询条件必须包含当前 openid，否则会被拒绝。文章列表中的点赞数直接来自 posts.likes，不需要为每张卡片额外查询 likes 集合。")

    t.h2("3.8  云函数设计与实现")
    t.p("系统共有七个云函数。六个业务云函数覆盖用户、文章和点赞，另有一个 getCoverUrls 云函数专门解决云存储私有读时的跨用户封面临时地址。所有函数都通过 cloud.getWXContext().OPENID 取身份，返回统一结构 { success, ... } 或 { success:false, code, message }。前端 utils/cloud.js 识别业务错误并统一提示。云函数清单如表3-2所示。")
    t.add_table(3, "云函数清单与职责", ["云函数", "主要功能", "输入", "关键校验/操作"], [
        ["getUserInfo", "获取/初始化用户，修改昵称头像", "action、nickname、avatarUrl", "OPENID 定位；只更新自己的文档；同环境"],
        ["publishPost", "发布文章", "title/content/category/summary/cover", "服务端校验字段；authorId 取 OPENID；authorName 查 users"],
        ["updatePost", "修改自己的文章", "postId + 文章字段", "先读文章并比较 authorId；更新白名单字段；清理旧封面"],
        ["deletePost", "删除自己的文章", "postId", "作者校验；删除文章、关联 likes 和封面"],
        ["toggleLike", "点赞/取消", "postId", "固定 _id；重建 likes 计数并回写"],
        ["updateView", "浏览量 +1", "postId", "db.command.inc(1) 原子更新"],
        ["getCoverUrls", "生成封面临时地址", "fileIDs[]", "校验 /covers/；只签名 posts 中使用的封面；管理端 getTempFileURL"],
    ], [1.0, 1.55, 1.55, 1.4], font_size=8.0)
    t.p("以 publishPost 为例，服务端会先规范化标题、正文、摘要和分类，拒绝空标题、空正文、非法分类、超长字段和不合法的封面路径；然后通过 users 集合读取作者昵称，把 authorId 设置为上下文 OPENID，createTime 和 updateTime 使用 db.serverDate()。整个过程不接受前端传入的 authorId 或用户身份。发布云函数与数据库的交互如图3-7所示。")
    t.figure(FIG_SEQ, 3, "云函数与数据库交互时序", width=5.45)
    t.p("如图3-7所示，云函数先与云存储/页面完成封面的上传与 fileID 返回，再进入业务函数；业务函数读取 users 取得作者昵称，向 posts 新增文档并返回 postId。getCoverUrls 是另一条读取链路：页面把 cloud:// 封面列表交给云函数，云函数确认这些 fileID 确实被 posts 使用后，以管理端权限换取临时 HTTPS 地址。两条链路都没有把临时地址写回数据库。")

    t.h2("3.9  云数据库与云存储实现")
    t.p("数据库集合通过云开发控制台创建，业务写操作全部由云函数完成，客户端安全规则只允许读取。三个集合的安全规则如表3-3所示。posts 的读取规则为 true、write 为 false；users 的 read/write 均为 false，资料只能通过 getUserInfo 云函数访问；likes 的读规则为 doc.openid == auth.openid，write 为 false。这样的规则保证客户端无法直接篡改文章、用户或点赞数据。")
    t.add_table(3, "数据库安全规则", ["集合", "read", "write", "设计说明"], [
        ["posts", "true", "false", "公开博客文章所有人可读，写操作只走云函数"],
        ["users", "false", "false", "资料通过 getUserInfo 返回，不暴露用户列表"],
        ["likes", "doc.openid == auth.openid", "false", "只读自己的点赞，点赞写操作走 toggleLike"],
    ], [0.8, 1.8, 0.7, 2.2], font_size=8.2)
    t.p("索引方面，posts 的 createTime、category+createTime、authorId+createTime 支撑首页、分类页和我的文章；users.openid 唯一索引保证一个 OPENID 一条资料；likes 的 postId、openid+createTime 以及 postId+openid 唯一索引支撑计数、我的点赞和重复点赞防护。实际创建的 7 个业务索引如表3-4所示。")
    t.add_table(3, "数据库业务索引", ["集合", "索引字段", "唯一", "主要用途"], [
        ["posts", "createTime 降序", "否", "首页全部文章倒序"],
        ["posts", "category 升序 + createTime 降序", "否", "分类列表"],
        ["posts", "authorId 升序 + createTime 降序", "否", "我的文章"],
        ["users", "openid 升序", "是", "按可信 OPENID 定位用户"],
        ["likes", "postId 升序", "否", "点赞计数和删除清理"],
        ["likes", "openid 升序 + createTime 降序", "否", "我的点赞分页"],
        ["likes", "postId 升序 + openid 升序", "是", "防止重复点赞"],
    ], [0.8, 2.35, 0.6, 1.85], font_size=8.2)
    t.p("云存储按用途分为 covers 和 avatars 两个目录，路径都包含上传者 OPENID，例如 covers/oHaU.../1796202529939-qlyek9pk.jpg。上传时 ownerKey 经过正则校验，服务端 publishPost、updatePost 和 deletePost 会解析 fileID 的路径，只允许引用和删除当前作者目录下的封面，防止用户拿到他人 fileID 后借管理端权限删除他人文件。")
    t.p("本项目在检查中发现云存储 ACL 实际为 PRIVATE，普通用户直接读取他人封面会返回 STORAGE_EXCEED_AUTHORITY[5][11]。尝试通过 setStorageAcl('READONLY') 和自定义规则修改时，云端返回 OperationDenied.FreePackageDenied，说明当前套餐不支持该管理操作。为了让功能在当前套餐下也能正常工作，新增 getCoverUrls 云函数：它只接受 cloud:// 且包含 /covers/ 的 fileID，查询 posts 确认真实使用后再调用 cloud.getTempFileURL，并显式请求 1 小时有效期；前端只缓存 8 分钟，避免平台忽略 maxAge 时使用过期地址。")
    t.p("需要区分两种方案。长期正确方案是在套餐允许后，把云存储权限设置为“所有用户可读，仅创建者及管理员可写”（READONLY），或使用自定义规则 {read: true, write: \"resource.openid == auth.openid\"}；这样客户端直接使用 cloud:// fileID 即可跨用户读取。当前代码的签名方案是套餐受限时的兼容方案，不会修改 posts.cover，也不需要重新上传历史图片。图3-8和图3-9预留云数据库集合和云函数目录截图位置，便于答辩时补充控制台证据。")
    t.figure(None, 3, "云数据库集合（待补充）", width=5.45,
             placeholder_note="此处预留真实截图位置\n请截取微信开发者工具云开发控制台中的 posts、users、likes 集合列表和文档字段\n不要使用虚构数据截图")
    t.figure(None, 3, "云函数目录（待补充）", width=5.45,
             placeholder_note="此处预留真实截图位置\n请截取 cloudfunctions 下 7 个云函数目录，或云开发控制台云函数列表\n需能看到 Active 状态")

    t.h2("3.10  系统安全与权限控制")
    t.p("系统的安全边界可以概括为“客户端只读、写操作云函数化、身份取上下文、文件按作者隔离”。发布时 authorId 来自 cloud.getWXContext().OPENID，ignores 前端传入的 authorId；修改和删除先读文章再比较作者；用户资料只更新自己的 users 文档；点赞和浏览量通过云函数写入；数据库安全规则禁止客户端直接写 posts、users、likes；云存储路径包含 OPENID，服务端删除前校验路径归属[6]。")
    t.p("跨用户封面读取是本次项目中重点处理的安全和可用性问题。云存储 ACL 为 PRIVATE 时，直接把 fileID 交给 image 组件只允许上传者本人查看；直接改为公开读又被套餐拒绝。因此系统把文章封面的读取改造成“公开文章封面签名”接口：只签名 posts 中真实存在的 /covers/ 文件，不签名头像和任意 fileID；签名地址有有效期，前端只缓存 8 分钟；数据库原字段不变。该方案没有扩大数据库写权限，也没有开放用户资料读取。")
    t.p("在异常处理方面，云函数对空标题、超长正文、非法分类、非法封面、非作者操作、文章不存在等情况返回明确错误码；前端统一通过 showError 提示。图片加载失败时，文章卡片和详情页显示分类占位或“封面暂时无法加载”，不把错误暴露成空白页面。需要指出的是，系统尚未接入微信内容安全接口，若公开发布仍需增加文本和图片内容审核。")

    # ==================================================================
    # 第四章
    # ==================================================================
    t.table_no = 0
    t.figure_no = 0
    t.h1("第四章  测试与小结")

    t.h2("4.1  测试环境")
    t.p("本次报告中的可复核测试在微信开发者工具、cloud1 云环境和浏览器 HTTP 客户端中完成。项目使用 Nodejs16.13 云函数运行时，基础库为 3.18.2，数据库集合为 posts、users、likes，云函数共 7 个。测试环境信息如表4-1所示。")
    t.add_table(4, "测试环境", ["项目", "配置/说明"], [
        ["开发工具", "微信开发者工具 2.02.2608070（本机环境）"],
        ["小程序 AppID", "wx925c6566c681d247"],
        ["云环境", "cloud1 / cloud1-d1gz7r2sjf72be78e"],
        ["云函数运行时", "Nodejs16.13，7 个函数状态 Active"],
        ["数据库", "posts、users、likes；7 个业务索引"],
        ["测试账号", "账号 A 为当前开发者工具登录账号；数据库中存在 B、C 作者文章"],
        ["编译结果", "开发者工具 CLI preview 成功，包体约 160.7 KB"],
    ], [1.35, 4.15], font_size=8.5)

    t.h2("4.2  系统功能测试")
    t.p("测试按照“浏览—发布—管理—互动—权限—跨用户图片”的顺序进行。表4-2列出测试用例。实际结果一栏只记录本次能够复核的页面数据、云函数返回或云端状态；未执行或数据不足的项目明确标为待补充，不写成通过。真机基本功能由项目开发者完成，但本报告没有取得可展示的真机截图和完整日志，因此不虚构真机性能或时延数据。")
    t.figure(FIG_TEST, 4, "系统测试流程", width=5.0)
    t.p("测试流程如图4-1所示：先准备 cloud1、云函数和集合，再执行功能测试；未通过项进入定位与修复，然后回归；功能通过后检查权限与异常，最后执行跨用户封面测试并记录结果。这个流程强调“发现问题后修复并回归”，而不是删除功能或绕过权限。")
    t.add_table(4, "功能测试用例与结果", ["编号", "测试内容与步骤", "预期结果", "实际结果", "结论"], [
        ["T01", "打开首页，读取文章列表", "按 createTime 倒序显示；无错误", "加载 3 篇文章，error 为空，封面字段存在", "通过"],
        ["T02", "点击四个分类 chip / 分类页", "按 category 筛选并更新数量", "接口层 category 查询返回；页面 chip 与分类页存在", "通过（接口）"],
        ["T03", "下拉刷新、触底分页", "重新加载第 0 页；滚动加载更多", "数据仅 3 篇，未触发 10 篇分页边界；代码路径存在", "待补充"],
        ["T04", "点击 B 的文章进入详情", "标题、作者、封面、正文正常", "详情加载 B 文章，coverUrl 存在，coverBroken=false，views 增加", "通过"],
        ["T05", "空标题或空正文发布", "前端/云函数拒绝，不写数据库", "云函数字段校验存在；未通过 UI 空表单自动化提交", "部分通过"],
        ["T06", "选择封面并发布", "上传云存储→写 posts→首页出现", "上传、发布成功；测试文章已清理", "通过（云端）"],
        ["T07", "编辑自己的文章", "回填、保存，列表与详情更新", "updatePost 修改标题成功", "通过（云端）"],
        ["T08", "删除自己的文章", "二次确认；删除文章、点赞、封面", "deletePost 返回成功，posts/likes 均为 0，封面不存在", "通过（云端）"],
        ["T09", "点赞、取消、再点赞", "likes 与 posts.likes 同步", "返回 1→0→1，likes 文档数一致", "通过"],
        ["T10", "打开详情更新浏览量", "views 原子 +1", "updateView 返回 views=1", "通过"],
        ["T11", "A 查看 B/C 文章封面", "A 能读取他人封面；详情不空白", "首页获得 B/C 的 coverUrl；详情 coverBroken=false；HTTP 200", "通过（A→B/C）"],
        ["T12", "修改昵称/头像并恢复", "users 更新；页面显示新资料", "getUserInfo update 成功，测试头像已删除", "通过"],
        ["T13", "客户端直接写 posts / 读 users", "安全规则拒绝", "客户端 posts.add 被拒绝，users 读取被拒绝", "通过"],
        ["T14", "非作者修改/删除文章", "服务端返回 FORBIDDEN", "代码作者校验与安全规则存在；未执行破坏性删除", "部分通过"],
        ["T15", "图片不存在或加载失败", "显示占位和提示，不出现大块空白", "binderror/占位逻辑存在；未伪造失败图片复现", "待补充"],
        ["T16", "空数据和查询失败", "显示空状态/错误重试", "空列表逻辑存在；当前数据库非空，错误态未复现", "部分通过"],
    ], [0.5, 1.55, 1.3, 1.6, 0.65], font_size=7.4)
    t.p("表4-2中 T03、T05、T14、T15、T16 没有写成完全通过。T03 是因为当前只有 3 篇文章，未触发 10 条分页边界；T05 是云函数校验路径存在，但没有把“空表单点击发布”的 UI 操作纳入本次可复核记录；T14 未对真实他人文章执行删除，以免造成不可恢复的数据损失；T15/T16 的视觉状态还需要在双账号或专门构造的异常数据下补充截图。这样的记录比把未测项目写成通过更符合课程设计的真实性要求。")

    t.h2("4.3  数据库与云函数测试")
    t.p("数据库与云函数测试关注云端状态、返回结构和安全规则。7 个云函数在 cloud1 中处于 Active，运行时为 Nodejs16.13；三个集合和 7 个业务索引已经建立。getUserInfo、publishPost、updatePost、deletePost、toggleLike、updateView 和 getCoverUrls 均执行了实际调用。表4-3列出主要验证项。")
    t.add_table(4, "数据库与云函数测试", ["测试项", "检查方式", "实际结果"], [
        ["函数部署", "云开发控制台/CLI 函数列表", "7 个函数 Active，Nodejs16.13"],
        ["集合与索引", "云端 describeCollection/listCollections", "3 个集合；7 个业务索引"],
        ["作者身份", "publishPost 返回文档 authorId", "与 cloud.getWXContext().OPENID 一致"],
        ["文章写入/删除", "publishPost、deletePost", "测试文章写入成功，删除后 posts=0"],
        ["点赞计数", "toggleLike + likes.count", "1→0→1，posts.likes 与文档数一致"],
        ["浏览量", "updateView", "views 0→1"],
        ["安全规则", "客户端 posts.add、users.get、likes 查询", "posts 写入被拒；users 读取被拒；无 openid 的 likes 查询被拒"],
        ["跨用户封面", "getCoverUrls + 无登录态 HTTP", "B/C 封面签名 URL 返回 200 image/jpeg"],
        ["完整编译", "开发者工具 CLI preview", "成功，包体约 160.7 KB"],
    ], [1.15, 2.0, 2.35], font_size=8.0)

    t.h2("4.4  多用户协同测试")
    t.p("多用户测试重点检查“同一篇文章的数据对所有人可读，但写操作只对作者开放；公开封面能被其他用户读取”。跨用户封面测试矩阵如表4-4所示。当前数据库中已有来自账号 A、B、C 的 3 篇文章。账号 A 是其中一篇的作者，另外两篇分别来自 B、C。A 的首页数据能看到三篇文章，其中 B、C 的 cloud:// 封面在解析后得到 coverUrl，详情页 coverBroken=false。对 B 的封面签名地址进行无登录态 HTTP GET，返回 200 和 image/jpeg。")
    t.add_table(4, "跨用户封面测试矩阵", ["访问者/对象", "A 的文章", "B 的文章", "C 的文章"], [
        ["账号 A", "可显示（自有）", "已验证可显示", "已验证可显示"],
        ["账号 B", "签名 URL 无登录态 HTTP 200；B 客户端 UI 待补", "可显示（自有）", "按同一签名机制"],
        ["账号 C", "按同一签名机制", "按同一签名机制", "可显示（自有）"],
    ], [0.9, 1.55, 1.5, 1.5], font_size=8.0)
    t.p("A→B/C 的读取已经实际验证；B/C→A 使用相同的 getCoverUrls 机制和同一云环境，签名地址不绑定具体用户，A 的封面地址同样返回 200。由于当前开发者工具只登录账号 A，本报告不能伪造 B 的界面截图；双账号 UI 的最终步骤已经写入测试清单，建议使用开发者工具「多账号调试」或用另一台手机扫码完成。")
    t.p("多用户协同还验证了点赞和权限：A 可以读取 B、C 的公开文章，但不能直接通过客户端写 posts；users 集合不可被客户端读取；点赞只能查询自己的 openid 记录。该结果与“公开读文章、作者写文章、用户私有资料”的设计一致。")

    t.h2("4.5  测试结果分析")
    t.p("从测试结果看，系统的核心云端链路已经打通：文章可以被写入、读取、编辑和删除；点赞数量与 likes 文档数一致；浏览量能够递增；7 个云函数均为 Active；完整项目能够通过开发者工具编译。跨用户封面的根因不是上传或字段格式，而是云存储 ACL 为 PRIVATE；在套餐不允许修改 ACL 的情况下，getCoverUrls 以服务端签名方式解决了公开文章封面的读取问题，且没有改变数据库字段、没有重传历史图片。")
    t.p("测试也暴露出一些需要继续完善的地方。第一，当前套餐无法执行存储 ACL 的 READONLY 设置，系统的长期权限方案仍应回到标准 ACL，签名方案是兼容层。第二，当前只有 3 篇文章，分页、极端长正文和多图数据量下的行为没有覆盖。第三，双账号 B→A 的界面截图、真机截图和云控制台截图还需要补充。第四，系统没有做性能压测，不能给出响应时间、并发量等未测指标。")
    t.p("在安全性方面，客户端直接写 posts、读取 users、无 openid 条件读取 likes 都被实际拒绝；文章写操作均由云函数完成。作者修改和删除的越权测试没有对真实文章执行破坏性操作，但代码和数据库规则均明确要求比较 authorId，后续可在临时测试文章上补做。总体上，项目已经达到课程设计“可运行、可演示、权限边界清晰”的目标，并保留了真实测试的限制说明。")

    t.h2("4.6  项目总结")
    t.p("本项目完成了基于微信小程序云开发的个人博客系统。系统包含八个页面、两个公共组件、三个云数据库集合、七个云函数和一套跨用户封面签名逻辑，实现了文章列表、详情、发布、编辑、删除、分类、个人中心、点赞、浏览量和云存储图片上传。项目采用原生 WXML、WXSS、JavaScript 和 JSON，没有引入额外前端框架；写操作集中在云函数中，身份从 OPENID 取得，作者权限在服务端校验。")
    t.p("在课程设计过程中，前端页面设计、云函数接口、数据库规则、索引和云存储权限被放在同一条链路上考虑，而不是只完成页面展示。尤其是跨用户图片问题，通过实际读取 cover 字段、调用 getTempFileURL、检查存储 ACL 和套餐限制，定位到“存储私有读”这一真实原因，再采用服务端签名做兼容处理，并补充了图片失败占位和缓存策略。这一过程体现了从现象到证据、从证据到修复的工程方法。")
    t.p("项目仍有改进空间，但当前版本已经能够作为课程设计成果展示，并且没有删除或改写既有文章数据。报告中的截图、测试结果和待补充项均按真实情况标注，未使用虚构截图或未测性能指标。")

    t.h2("4.7  项目不足与改进方向")
    t.p("第一，云存储 ACL 仍为 PRIVATE，建议在套餐允许后改为 READONLY，或设置 read=true、write=resource.openid == auth.openid 的自定义规则；改完后可直接使用 cloud:// fileID，签名云函数可作为兼容层保留或简化。第二，系统未接入微信内容安全接口，公开上线前应增加文本和图片审核。第三，正文仅支持纯文本，未提供富文本或 Markdown 编辑；如果课程展示需要更丰富排版，可在保证安全的前提下增加受控的 Markdown 渲染。")
    t.p("第四，浏览量按打开详情次数递增，未做按用户去重或防刷；如用于正式统计，可增加访问令牌、时间窗口或缓存。第五，当前测试数据量较小，分页、搜索和大量评论等场景未覆盖；后续可增加分页测试数据、索引复核和压力测试。第六，可增加评论、草稿箱、文章搜索、后台管理和图片压缩等扩展功能，但应继续保持“写操作云函数化、权限服务端校验”的原则。")

    # ==================================================================
    # 第五章
    # ==================================================================
    t.h1("第五章  参考文献")
    t.p("本报告在技术说明、权限设计和数据库设计中参考了以下资料。参考文献采用 GB/T 7714 顺序编码制，正文中的引用序号与文末编号一一对应。", first_line=True)
    refs = [
        "[1] 微信团队. 微信小程序开发文档[EB/OL]. [2026-12-02]. https://developers.weixin.qq.com/miniprogram/dev/framework/.",
        "[2] 微信团队. 微信云开发文档[EB/OL]. [2026-12-02]. https://developers.weixin.qq.com/miniprogram/dev/wxcloudservice/wxcloud/.",
        "[3] 微信团队. 云函数[EB/OL]. [2026-12-02]. https://developers.weixin.qq.com/miniprogram/dev/wxcloudservice/wxcloud/guide/functions.html.",
        "[4] 微信团队. 云数据库[EB/OL]. [2026-12-02]. https://developers.weixin.qq.com/miniprogram/dev/wxcloudservice/wxcloud/guide/database.html.",
        "[5] 微信团队. 云存储[EB/OL]. [2026-12-02]. https://developers.weixin.qq.com/miniprogram/dev/wxcloudservice/wxcloud/guide/storage.html.",
        "[6] 微信团队. 数据库安全规则[EB/OL]. [2026-12-02]. https://developers.weixin.qq.com/miniprogram/dev/wxcloudservice/wxcloud/guide/database/security-rules.html.",
        "[7] Ecma International. ECMA-262: ECMAScript 2024 Language Specification[S/OL]. 15th ed. Geneva: Ecma International, 2024[2026-12-02]. https://ecma-international.org/publications-and-standards/standards/ecma-262/.",
        "[8] 王珊, 萨师煊. 数据库系统概论: 第5版[M]. 北京: 高等教育出版社, 2014.",
        "[9] 张海藩, 牟永敏. 软件工程导论: 第6版[M]. 北京: 清华大学出版社, 2013.",
        "[10] MDN Web Docs. JavaScript 参考[EB/OL]. [2026-12-02]. https://developer.mozilla.org/zh-CN/docs/Web/JavaScript.",
        "[11] 腾讯云开发. Manager Node SDK 文档[EB/OL]. [2026-12-02]. https://docs.cloudbase.net/api-reference/manager/node/introduction.",
    ]
    for ref in refs:
        t.ref(ref)

    # ==================================================================
    # 附录
    # ==================================================================
    t.table_no = 0
    t.figure_no = 0
    t.h1("附录 A  尚需补充的信息与截图清单")
    t.p("本报告已经完成正文、图表和参考文献。以下内容涉及学生本人信息、学院课程安排或无法在报告生成环境中自动截取的界面，必须由学生在提交前确认或补充；待补充信息和截图清单分别如表A-1和表A-2所示。未确认前不应填写猜测内容。")
    t.add_table("A", "尚需补充的信息", ["编号", "待补充内容", "当前处理", "建议操作"], [
        ["A1", "指导教师姓名", "封面表格第 6 行留空", "在封面表格填写真实姓名"],
        ["A2", "课程名称", "封面课程名称下划线留空", "填写课程实际名称"],
        ["A3", "学期", "封面学年后保留 ______学期", "填写第一/第二学期"],
        ["A4", "封面日期", "年 月 保持空白", "提交前按学院要求填写"],
        ["A5", "真机测试截图", "报告未放入真机截图", "使用手机微信打开预览版并截图"],
        ["A6", "B→A 双账号 UI 截图", "已验证 A→B/C；B→A 仅有签名 URL 证据", "用账号 B 扫码查看 A 文章并截图"],
        ["A7", "云存储 ACL 设置截图（可选）", "当前套餐无法修改，保留签名兼容层", "激活可用套餐后设置 READONLY 并截图"],
    ], [0.55, 1.55, 1.75, 1.65], font_size=8.0)
    t.add_table("A", "报告截图清单", ["编号", "截图内容", "状态", "说明"], [
        ["S1", "微信开发者工具项目整体结构", "待补充", "报告图3-1占位，展开 miniprogram 和 cloudfunctions 后截图"],
        ["S2", "小程序首页", "已提供", "images/screens/fig-home-top.png"],
        ["S3", "首页文章列表（跨用户封面）", "已提供", "images/screens/fig-home-list.png，账号 A 查看 B/C 文章"],
        ["S4", "博客文章详情", "已提供", "images/screens/fig-detail.png，账号 A 查看 B 的文章"],
        ["S5", "文章发布页面", "已提供", "images/screens/fig-publish.png"],
        ["S6", "个人中心", "已提供", "images/screens/fig-user.png"],
        ["S7", "云数据库集合", "待补充", "报告图3-8占位，截取 posts/users/likes 集合与字段"],
        ["S8", "云函数目录/列表", "待补充", "报告图3-9占位，需显示 7 个函数及 Active 状态"],
    ], [0.55, 1.55, 1.1, 2.3], font_size=7.8)
    t.p("提交前建议在 Word 中检查以下事项：封面个人信息是否正确；目录页码是否已更新（必要时按 Ctrl+A 后按 F9）；所有图表编号在正文中均有引用；截图占位符已替换为真实截图；参考文献编号与正文引用对应；PDF 与 DOCX 内容一致。")
    t.p("本报告正文中的项目数据来自 D:\\Wechat_BlogProject 的实际源代码和 cloud1 环境检查结果。报告没有修改小程序业务代码，没有删除任何文章或云文件，也没有编造指导教师、课程名称、测试截图或性能指标。")

    t.save(OUT_DOCX)
    print("saved", OUT_DOCX)


if __name__ == "__main__":
    build()