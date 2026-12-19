import { createRouter, createWebHistory } from 'vue-router'
import {webStore} from '@/stores/store'
import {ElMessage} from 'element-plus'
import { getuserinfo } from '@/api/user_api'
import { recordPageView } from '@/utils/viewTracker'
const SITE_TITLE = '广东省岭南工商第一技师学院课程思政素材库'
const router = createRouter({
  history: createWebHistory(),
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    return { top: 0 }
  },
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/login.vue'),
      meta: {
        title: '登录'
      }
    },
    {
      path: '/',
      name: 'home',
      component: () => import('../views/web/index.vue'),
      meta: {
        title: '首页'
      }
    },
    {
      path: '/searchresult',
      name: 'searchresult',
      component: () => import('../views/web/searchresult.vue'),
      meta: {
        title: '搜索结果'
      }
    },
    {
      path: '/article/:id',
      name: 'article',
      component: () => import('../views/web/article.vue'),
      meta: {
        title: '文章详情'
      }
    },
    {
      path: '/preview/:id',
      name: 'preview',
      component: () => import('../views/admin/preview.vue'),
      meta: {
        title: '预览素材',
        is_login: true,
        roles: ['Admin', 'Party', 'Ideological', 'Headman']
      }
    },
    {
      path: '/editarticle/:id',
      name: 'editarticle',
      component: () => import('../views/admin/editarticle.vue'),
      meta: {
        title: '编辑素材',
        is_login: true,
        roles: ['Admin', 'Party', 'Ideological', 'Headman']
      }
    },
    {
      path: '/previewarticle',
      name: 'previewarticle',
      component: () => import('../views/web/previewarticle.vue'),
      meta: {
        title: '预览提交'
      }
    },
    {
      path: '/newslist',
      name: 'newslist',
      component: () => import('../views/web/newslist.vue'),
      meta: {
        title: '新闻列表'
      }
    },
    {
      path: '/add_news',
      name: 'add_news',
      component: () => import('../views/web/addnews.vue'),
      meta: {
        title: '添加新闻'
      }
    },
    {
      path: '/about',
      name: 'about',
      component: () => import('../views/web/about.vue'),
      meta: {
        title: '关于我们'
      }
    },
    {
      path: '/movielist',
      name: 'movielist',
      component: () => import('../views/web/movielist.vue'),
      meta: {
        title: '红色电影'
      }
    },
    {
      path: '/movie/:id',
      name: 'moviedetail',
      component: () => import('../views/web/moviedetail.vue'),
      meta: {
        title: '电影详情'
      }
    },
    {
      path: '/addmovie',
      redirect: '/admin/addmovie',
    },
    {
      path: '/404',
      name: '404',
      component: () => import('../views/exception/404.vue'),
      meta: {
        title: '404'
      }
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('../views/admin/home.vue'),
      meta: {
        is_login: true,  // 修改为需要登录
        title: '管理后台'
      },
      children: [
        {
          path: '',
          name: 'admin-home',
          redirect: '/admin/dashboard',
        },
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('../views/admin/dashboard.vue'),
          meta: {
            title: '数据大屏',
            is_login: true  // 添加登录要求
          }
        },
        {
          path: 'audit',
          name: 'audit',
          component: () => import('../views/admin/audit.vue'),
          meta: {
            title: '素材审核',
            is_login: true  // 添加登录要求
          }
        },
        {
          path: 'movieaudit',
          name: 'movieaudit',
          component: () => import('../views/admin/movieaudit.vue'),
          meta: {
            title: '电影审核',
            is_login: true,
            role: 'Ideological'
          }
        },
        {
          path: 'addmovie',
          name: 'addmovie',
          component: () => import('../views/admin/addmovie.vue'),
          meta: {
            title: '电影上传',
            is_login: true,
            roles: ['Admin', 'Ideological']
          }
        },
        {
          path: 'submissionsetting',
          name: 'submissionsetting',
          component: () => import('../views/admin/submissionsetting.vue'),
          meta: {
            title: '投稿设置',
            is_login: true,
            role: 'Ideological'
          }
        },
        {
          path: 'partyreject',
          name: 'partyreject',
          component: () => import('../views/admin/partyreject.vue'),
          meta: {
            title: '党办驳回',
            is_login: true  // 添加登录要求
          }
        },
        {
          path: 'isreview',
          name: 'isreview',
          component: () => import('../views/admin/isreview.vue'),
          meta: {
            title: '已审核素材',
            is_login: true  // 添加登录要求
          }
        },
        {
          path: 'records',
          name: 'records',
          component: () => import('../views/admin/records.vue'),
          meta: {
            title: '审核记录',
            is_login: true,  // 添加登录要求
            roles: ['Admin', 'Ideological']
          }
        },
        {
          path: 'operationrecord',
          name: 'operationrecord',
          component: () => import('../views/admin/operationrecord.vue'),
          meta: {
            title: '操作日志',
            is_login: true,  // 添加登录要求
            roles: ['Admin', 'Ideological']
          }
        },
        {
          path: 'profile',
          name: 'profile',
          component: () => import('../views/admin/profile.vue'),
          meta: {
            title: '个人中心',
            is_login: true  // 添加登录要求
          }
        },
        {
          path: 'log',
          name: 'log',
          component: () => import('../views/admin/log.vue'),
          meta: {
            title: '系统日志',
            is_login: true,  // 添加登录要求
            roles: ['Admin', 'Ideological']
          }
        },
        {
          path: 'theme',
          name: 'theme',
          component: () => import('../views/admin/theme.vue'),
          meta: {
            title: '主题设置',
            is_login: true  // 添加登录要求
          }
        },
        {
          path: 'usermange',
          name: 'usermange',
          component: () => import('../views/admin/usermanage.vue'),
          meta: {
            title: '用户管理',
            is_login: true,  // 添加登录要求
            roles: ['Admin', 'Ideological']
          }
        },
        {
          path: 'indexset',
          name: 'indexset',
          component: () => import('../views/admin/indexset.vue'),
          meta: {
            title: '首页设置',
            is_login: true,
            roles: ['Admin', 'Ideological']
          }
        }
      ],
    },
  ],
})

export default router

// 路由前置守卫，判断是否登录
router.beforeEach(async (to, from, next) => {
  const store = webStore()
  const token = localStorage.getItem('token')
  
  // 如果需要登录
  if (to.meta.is_login) {
    // 如果没有token，直接跳转到登录页
    if (!token) {
      ElMessage({
        message: "请登录后访问",
        type: "warning",
      })
      next({name: "login"})
      return
    }
    
    // 如果有token但用户信息为空，尝试恢复用户信息
    if (store.user.role === "") {
      try {
        const userInfo = await getuserinfo()
        if (userInfo.code === 200) {
          store.setUser({
            username: userInfo.data.username || '',
            realname: userInfo.data.realname || '',
            department: userInfo.data.department || '',
            role: userInfo.data.role || ''
          })
        } else {
          throw new Error('获取用户信息失败')
        }
      } catch {
        localStorage.removeItem('token')
        store.clearUser()
        ElMessage({
          message: "登录已过期，请重新登录",
          type: "warning",
        })
        next({name: "login"})
        return
      }
    }
  }

  // 仅允许指定角色访问的页面
  if (to.meta.role && store.user.role !== to.meta.role) {
    ElMessage({
      message: '无权限访问该页面',
      type: 'warning',
    })
    next({name: "dashboard"})
    return
  }
  if (Array.isArray(to.meta.roles) && !to.meta.roles.includes(store.user.role)) {
    ElMessage({
      message: '无权限访问该页面',
      type: 'warning',
    })
    next({name: "dashboard"})
    return
  }

  // 放行
  next()
})

// 全局记录所有路由页面浏览，包含前台菜单页、后台管理页、登录页等，全部不去重。
// 文章详情由 article.vue 在数据加载成功后记录 article_view，避免失败页面被误计。
router.afterEach((to, from, failure) => {
  if (failure) {
    return
  }
  document.title = to.meta?.title ? `${to.meta.title} - ${SITE_TITLE}` : SITE_TITLE
  if (to.name === 'article') {
    return
  }
  recordPageView(to)
})
