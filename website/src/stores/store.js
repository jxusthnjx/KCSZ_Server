import { defineStore } from 'pinia'

export const webStore = defineStore('kcsz', {
  state: () => {
    return {
      user: {
        username: '',
        realname: '',
        department: '',
        role: '',
      },
      categories: [
        {
          value: '国家意识',
          label: '国家意识',
          children: [
            {
              value: '国情观念',
              label: '国情观念',
              children: [
                { value: '家国情怀', label: '家国情怀' },
                { value: '国家利益', label: '国家利益' },
                { value: '文化自信', label: '文化自信' },
                { value: '民族自信', label: '民族自信' },
                { value: '民族品牌', label: '民族品牌' },
                { value: '红色文化', label: '红色文化' },
                { value: '公民意识', label: '公民意识' },
                { value: '消费升级', label: '消费升级' }
              ]
            },
            {
              value: '国际视野',
              label: '国际视野',
              children: [
                { value: '全球化意识', label: '全球化意识' },
                { value: '核心技术', label: '核心技术' },
                { value: '贸易摩擦', label: '贸易摩擦' },
                { value: '文化差异', label: '文化差异' },
                { value: '文化融合', label: '文化融合' }
              ]
            }
          ]
        },
        {
          value: '职业素养',
          label: '职业素养',
          children: [
            {
              value: '职业操守',
              label: '职业操守',
              children: [
                { value: '爱岗敬业', label: '爱岗敬业' },
                { value: '吃苦耐劳', label: '吃苦耐劳' },
                { value: '诚实守信', label: '诚实守信' },
                { value: '忠诚担当', label: '忠诚担当' }
              ]
            },
            {
              value: '职业情怀',
              label: '职业情怀',
              children: [
                { value: '职业认同', label: '职业认同' },
                { value: '服务意识', label: '服务意识' },
                { value: '客户意识', label: '客户意识' },
                { value: '品牌意识', label: '品牌意识' },
                { value: '企业精神', label: '企业精神' },
                { value: '企业文化', label: '企业文化' },
                { value: '企业责任', label: '企业责任' }
              ]
            },
            {
              value: '职业能力',
              label: '职业能力',
              children: [
                { value: '自我学习', label: '自我学习' },
                { value: '沟通表达', label: '沟通表达' },
                { value: '团队合作', label: '团队合作' },
                { value: '解决问题', label: '解决问题' }
              ]
            }
          ]
        },
        {
          value: '人文素养',
          label: '人文素养',
          children: [
            {
              value: '明德修养',
              label: '明德修养',
              children: [
                { value: '职业文化', label: '职业文化' },
                { value: '诚实守信', label: '诚实守信' },
                { value: '砥砺知行', label: '砥砺知行' },
                { value: '坚韧乐观', label: '坚韧乐观' },
                { value: '积极心理', label: '积极心理' },
                { value: '爱心教育', label: '爱心教育' }
              ]
            },
            {
              value: '审美情趣',
              label: '审美情趣',
              children: [
                { value: '专业艺术', label: '专业艺术' },
                { value: '专业美学', label: '专业美学' },
                { value: '审美价值', label: '审美价值' },
                { value: '影视艺术', label: '影视艺术' },
                { value: '外观造型', label: '外观造型' }
              ]
            },
            {
              value: '人文精神',
              label: '人文精神',
              children: [
                { value: '传统文化', label: '传统文化' },
                { value: '人文和谐', label: '人文和谐' },
                { value: '商业文化', label: '商业文化' },
                { value: '历史人文', label: '历史人文' },
                { value: '岭南文化', label: '岭南文化' }
              ]
            }
          ]
        },
        {
          value: '技术思想',
          label: '技术思想',
          children: [
            {
              value: '科学精神',
              label: '科学精神',
              children: [
                { value: '严谨理性', label: '严谨理性' },
                { value: '批判质疑', label: '批判质疑' },
                { value: '实证求真', label: '实证求真' },
                { value: '求真务实', label: '求真务实' },
                { value: '独立思考', label: '独立思考' },
                { value: '自主探索', label: '自主探索' }
              ]
            },
            {
              value: '规则意识',
              label: '规则意识',
              children: [
                { value: '遵从伦理', label: '遵从伦理' },
                { value: '操作规范', label: '操作规范' },
                { value: '版权保护', label: '版权保护' },
                { value: '成本控制', label: '成本控制' },
                { value: '生态环保', label: '生态环保' },
                { value: '风险管控', label: '风险管控' }
              ]
            }
          ]
        },
        {
          value: '工匠精神',
          label: '工匠精神',
          children: [
            {
              value: '严谨细致',
              label: '严谨细致',
              children: [
                { value: '严谨细致', label: '严谨细致' },
              ]
            },
            {
              value: '精益求精',
              label: '精益求精',
              children: [
                { value: '精益求精', label: '精益求精' },
              ]
            },
            {
              value: '专注一心',
              label: '专注一心',
              children: [
                { value: '专注一心', label: '专注一心' },
              ]
            },
            {
              value: '终生学习',
              label: '终生学习',
              children: [
                { value: '终生学习', label: '终生学习' },
              ]
            },
            {
              value: '匠心制造',
              label: '匠心制造',
              children: [
                { value: '匠心制造', label: '匠心制造' },
              ]
            },
            {
              value: '勤奋执着',
              label: '勤奋执着',
              children: [
                { value: '勤奋执着', label: '勤奋执着' },
              ]
            },
            {
              value: '追求卓越',
              label: '追求卓越',
              children: [
                { value: '追求卓越', label: '追求卓越' },
              ]
            }
          ]
        },
        {
          value: '创新创业',
          label: '创新创业',
          children: [
            {
              value: '创新思维',
              label: '创新思维',
              children: [
                { value: '与时俱进', label: '与时俱进' },
                { value: '创新精神', label: '创新精神' },
                { value: '发展理念', label: '发展理念' },
                { value: '跨界融合', label: '跨界融合' }
              ]
            },
            {
              value: '实践创新',
              label: '实践创新',
              children: [
                { value: '崇岗实践', label: '崇岗实践' },
                { value: '技术运用', label: '技术运用' },
                { value: '技术创新', label: '技术创新' },
                { value: '人性化设计', label: '人性化设计' },
                { value: '创意设计', label: '创意设计' },
                { value: '技艺相融', label: '技艺相融' }
              ]
            },
            {
              value: '创业意识',
              label: '创业意识',
              children: [
                { value: '诚信经营', label: '诚信经营' },
                { value: '契约精神', label: '契约精神' },
                { value: '互利共赢', label: '互利共赢' },
                { value: '社会责任', label: '社会责任' },
                { value: '创业能力', label: '创业能力' }
              ]
            }
          ]
        },
        {
          value: '其他',
          label: '其他',
          children: [
            { value: '其他', label: '其他', children: [{ value: '其他', label: '其他' }] }
          ]
        }
      ],
      gettypeone(str) {
        // 遍历一级节点
        for (const category of this.categories) {
          // 如果直接匹配一级节点
          if (category.value === str) {
            return category.value;
          }
          // 遍历二级节点
          for (const subCategory of category.children) {
            // 如果匹配二级节点
            if (subCategory.value === str) {
              return category.value;
            }
            // 遍历三级节点
            for (const item of subCategory.children) {
              // 如果匹配三级节点
              if (item.value === str) {
                return category.value;
              }
            }
          }
        }
        return ''; // 如果没有找到匹配项，返回空字符串
      },
      majors: [
        {
          value: '所有专业',
          label: '所有专业',
        },
        {
          value: '机械类专业',
          label: '机械类专业',
        },
        {
          value: '机电类专业',
          label: '机电类专业',
        },
        {
          value: '商务类专业',
          label: '商务类专业',
        },
        {
          value: '计算机类专业',
          label: '计算机类专业',
        },
        {
          value: '艺术类专业',
          label: '艺术类专业',
        },
        {
          value: '汽车类专业',
          label: '汽车类专业',
        }
      ],
      departments: [
        {
          value: '韶关校区',
          label: '韶关校区',
        },
        {
          value: '公共基础课教学部',
          label: '公共基础课教学部',
        },
        {
          value: '数字创意学院',
          label: '数字创意学院',
        },
        {
          value: '机电工程学院',
          label: '机电工程学院',
        },
        {
          value: '汽车学院',
          label: '汽车学院',
        },
        {
          value: '商务学院',
          label: '商务学院',
        },
        {
          value: '艺术设计学院',
          label: '艺术设计学院',
        },
        {
          value: '机械制造学院',
          label: '机械制造学院',
        },
        {
          value: '思想政治课教学部',
          label: '思想政治课教学部',
        },
        {
          value: '党办',
          label: '党办',
        }
      ],
      //菜单
      menu: [
        {
          id: '0',
          title: '数据大屏',
          path: '/admin/dashboard',
          icon: 'TrendCharts',
          children: []
        },
        {
          id: '1',
          title: '素材管理',
          path: '/admin',
          icon: 'PictureFilled',
          children: [
            {
              id: '11',
              title: '素材审核',
              path: '/admin/audit',
              icon: 'Edit'
            },
            {
              id: '15',
              title: '电影审核',
              path: '/admin/movieaudit',
              icon: 'Film'
            },
            {
              id: '16',
              title: '电影上传',
              path: '/admin/addmovie',
              icon: 'UploadFilled'
            },
            {
              id: '12',
              title: '党办驳回',
              path: '/admin/partyreject',
              icon: 'WarnTriangleFilled'
            },
            {
              id: '13',
              title: '已审核素材',
              path: '/admin/isreview',
              icon: 'SuccessFilled'
            },
            {
              id: '14',
              title: '审核记录',
              path: '/admin/records',
              icon: 'Document'
            }
          ]
        },
        {
          id: '2',
          title: '操作日志',
          path: '/admin/operationrecord',
          icon: 'List',
          children: []
        },
        {
          id: '3',
          title: '个人中心',
          path: '/admin/profile',
          icon: 'UserFilled',
          children: []
        },
        {
          id: '4',
          title: '网站管理',
          path: '/admin',
          icon: 'Tools',
          children: [
            {
              id: '41',
              title: '用户管理',
              path: '/admin/usermange',
              icon: 'User'
            },
            {
              id: '42',
              title: '首页设置',
              path: '/admin/indexset',
              icon: 'Edit'
            },
            {
              id: '43',
              title: '系统日志',
              path: '/admin/log',
              icon: 'Tools'
            },
            {
              id: '44',
              title: '投稿设置',
              path: '/admin/submissionsetting',
              icon: 'Promotion'
            }
          ]
        }
      ],
      // 根据用户角色获取菜单
      getMenuByRole(role) {
        const canViewAdminLogs = role === 'Admin' || role === 'Ideological'
        return this.menu
          .filter(item => ['0', '1', '2', '3', '4'].includes(item.id))
          .filter(item => item.id !== '2' || canViewAdminLogs)
          .map(item => {
            if (!item.children || item.children.length === 0) {
              return item
            }
            return {
              ...item,
              children: item.children.filter(
                child => {
                  if (['15', '44'].includes(child.id)) return role === 'Ideological'
                  if (child.id === '16') return ['Admin', 'Ideological'].includes(role)
                  if (['14', '41', '42', '43'].includes(child.id)) return canViewAdminLogs
                  return true
                }
              )
            }
          })
          .filter(item => item.id !== '4' || (item.children && item.children.length > 0))
      }
    }
  },
  actions: {
    setUser(user) {
      this.user = user
    },
    setToken(token) {
      this.token = token
    },
    clearUser() {
      this.user = {
        username: '',
        realname: '',
        department: '',
        role: '',
      }
    },
    clearToken() {
      this.token = ''
    }

  }
  //清空storage

})
