<template>
  <div class="a">
    <div class="top">
      <a class="logo" href="#">
        <img src="@/assets/images/login/logo.png" alt="广东省岭南工商第一技师学院">
      </a>
    </div>
    <!-- 登录框 -->
    <div class="login_box">
      <div class="login_nav">
        <el-form :model="param" :rules="rules" ref="loginForm" class="layui-form layui-same">
          <h2>管理员登录</h2>
          <el-form-item style="margin-bottom: 20px;font-size: 16px;" prop="username">
            <el-input v-model="param.username" style="height: 40px;" placeholder="请输入账号"><template #prepend>
                            <el-icon>
                                <User />
                            </el-icon>
                        </template></el-input>
          </el-form-item>
          <el-form-item style="margin-bottom: 20px;font-size: 16px;" prop="password">
            <el-input v-model="param.password" style="height: 40px;" placeholder="请输入密码" type="password" @keyup.enter="submitForm()"><template #prepend>
                            <el-icon>
                                <Lock />
                            </el-icon>
                        </template></el-input>
          </el-form-item>
          <el-form-item style="margin-bottom: 20px;font-size: 16px;" prop="captcha_text">
            <el-input
              v-model="param.captcha_text"
              style="height: 40px; width: 180px;"
              placeholder="请输入验证码"
              maxlength="6"
              @keyup.enter="submitForm()"
            />
            <img
              :src="captchaImg"
              @click="getCaptcha"
              role="button"
              tabindex="0"
              aria-label="刷新验证码"
              @keydown.enter="getCaptcha"
              @keydown.space.prevent="getCaptcha"
              style="height: 40px; margin-left: 10px; cursor: pointer; vertical-align: middle; float: right;"
              :title="'点击刷新验证码'"
            />
          </el-form-item>
          <!--div class="pwd-tips">
                    <el-checkbox class="pwd-checkbox" v-model="checked" label="记住密码" />
                </div> -->
                <el-button class="login-btn" round type="danger" size="large" :loading="loading" @click="submitForm()">登  录</el-button>
                <p class="login-tips">Tips : 账号由思政部提供。</p>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue';
//import { useTabsStore } from '@/store/tabs';
//import { usePermissStore } from '@/store/permiss';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
//import { FormInstance, FormRules } from 'element-plus';
import { User, Lock } from '@element-plus/icons-vue'
import { webStore } from '@/stores/store';
import { login,getuserinfo } from '@/api/user_api';
import axios from 'axios';
const baseUrl = import.meta.env.VITE_API_BASE_URL
const loginForm = ref(null);  // 添加表单引用
// 登录凭据只保存在当前页面内存中，禁止写入 localStorage
try {
    localStorage.removeItem('login-param');
} catch {
    // 忽略本地存储不可用的情况
}

const router = useRouter();//路由
const param = reactive({//登录参数
    username: '',
    password: '',
    captcha_id: '',
    captcha_text: ''
});

const rules = {//表单验证规则
    username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
    password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
    captcha_text: [{ required: true, message: '请输入验证码', trigger: 'blur' }]
};

//const permiss = usePermissStore();//权限

const loading = ref(false);
const store = webStore();
const captchaImg = ref('');
let captchaObjectUrl = '';

const releaseCaptchaObjectUrl = () => {
    if (captchaObjectUrl) {
        URL.revokeObjectURL(captchaObjectUrl);
        captchaObjectUrl = '';
    }
};

const getCaptcha = async () => {
  try {
    // 直接用axios请求，获取blob和header
    const res = await axios.get(`${baseUrl}/v1/user/getcaptcha`, {
      responseType: 'blob'
    });
    // 生成图片URL并释放上一张验证码占用的内存
    releaseCaptchaObjectUrl();
    captchaObjectUrl = URL.createObjectURL(res.data);
    captchaImg.value = captchaObjectUrl;
    // 获取验证码ID
    param.captcha_id = res.headers['x-captcha-id'];
    // 清空输入
    param.captcha_text = '';
  } catch (error) {
    if (!error?.isGloballyNotified) ElMessage.error('获取验证码失败');
  }
}


onMounted(() => {
  localStorage.removeItem('login-param')
  getCaptcha()
})

onUnmounted(() => {
  releaseCaptchaObjectUrl()
})

const submitForm = () => {
    if (!loginForm.value) return;
    loginForm.value.validate(async (valid) => {
        if (valid) {
            try {
                loading.value = true;
                const res = await login(param);
                
                if (res.code === 200) {
                    // 存储token
                    localStorage.setItem('token', res.data.token);
                    localStorage.setItem('user_name', param.username);
                    
                    // 获取用户信息
                    try {
                        const userInfo = await getuserinfo();
                        if (userInfo.code === 200) {
                            store.$patch({
                                user: {
                                    username: userInfo.data.username || '',
                                    realname: userInfo.data.realname || '',
                                    department: userInfo.data.department || '',
                                    role: userInfo.data.role || ''
                                }
                            });
                        } else {
                            throw new Error('获取用户信息失败');
                        }
                    } catch {
                        ElMessage.warning('获取用户信息失败');
                    }
                    
                    localStorage.removeItem('login-param');
                    
                    ElMessage.success('登录成功');
                    router.push('/admin');
                } else {
                    // 处理验证码相关错误
                    if (res.code === 403) {
                        ElMessage.error(res.msg || '验证码错误或已过期');
                        getCaptcha(); // 刷新验证码
                    } else {
                        ElMessage.error(res.msg || '登录失败');
                    }
                }
            } catch (error) {
                if (!error?.isGloballyNotified) ElMessage.error('登录失败，请稍后重试');
                getCaptcha();
            } finally {
                loading.value = false;
            }
        } else {
            ElMessage.error('请填写完整的登录信息');
            return false;
        }
    });
};

//const tabs = useTabsStore();//标签
//tabs.clearTabs();//清除标签
</script>

<style scoped>
.a {
  min-height: 100vh;
  margin: 0;
  padding: 0;
  list-style: none;
  font-weight: 400;
  color: #333;
  font-size: 15px;
  font-family: 'FZBIAOYSJW' !important;
  background: #fbf5ef;
}

.top {
  width: 100%;
  max-width: 1200px;
  margin: 0 auto;
  overflow: hidden;
  padding: 0;
  position: relative;
}

.top .logo {
  display: inline-block;
  max-width: 100%;
}

.top .logo img {
  display: block;
  max-width: 100%;
  height: auto;
}

.login_box {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  min-height: 640px;
  padding: 24px;
  box-sizing: border-box;
  background: url('@/assets/images/login/login_bg.webp') no-repeat center / cover;
  overflow: hidden;
}

.login_nav {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  width: min(1200px, 100%);
  min-height: 560px;
  margin: 0 auto;
  overflow: hidden;
}

#login {
  top: 50%;
  margin-top: -200px;
}

.layui-same {
  position: relative;
  width: min(375px, 100%);
  min-height: 300px;
  padding: 30px;
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
  -webkit-box-sizing: border-box;
  -moz-box-sizing: border-box;
  box-sizing: border-box;
}

.layui-same h2 {
  width: 100%;
  height: 50px;
  line-height: 50px;
  font-size: 20px;
  font-weight: 300;
  text-align: center;
  margin-bottom: 20px;
  overflow: hidden;
  border-bottom: 1px solid #e5e5e5;
}

.layui-form-item {
  margin-bottom: 20px;
  clear: both;
}
.pwd-tips {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 14px;
    margin: -10px 0 10px;
    color: #787878;
}

.pwd-checkbox {
    height: auto;
}

.login-btn {
    display: block;
    width: 100%;
}

.login-tips {
    font-size: 12px;
    color: #999;
}

@media (max-width: 900px) {
  .login_box {
    align-items: flex-start;
    min-height: auto;
    padding: 36px 20px 48px;
  }

  .login_nav {
    justify-content: center;
    min-height: auto;
  }
}

@media (max-width: 480px) {
  .login_box {
    padding: 28px 14px 36px;
  }

  .layui-same {
    padding: 24px 18px;
  }

  .layui-same h2 {
    margin-bottom: 16px;
    font-size: 19px;
  }
}
</style>
