import { ElLoading } from 'element-plus'
import 'element-plus/es/components/loading/style/css'

// 仅后台页面使用 v-loading，避免把整组 Element Plus 依赖带入公共首屏
export const vLoading = ElLoading.directive
