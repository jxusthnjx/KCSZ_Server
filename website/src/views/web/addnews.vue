<template>
  <div class="pub-page addnews-page">
    <Header :title="'在线投稿'"></Header>

    <section v-if="!checkingSubmission && submissionEnabled" class="pub-hero">
      <span class="pub-hero__watermark" aria-hidden="true">★</span>
      <div class="pub-shell pub-hero__inner">
        <div class="pub-hero__main">
          <div class="pub-hero__eyebrow">共建共享 · 三全育人</div>
          <h1 class="pub-hero__title">在线投稿</h1>
          <p class="pub-hero__desc">欢迎投稿课程思政素材，经“学院 → 思政教学部 → 党办”三级审核通过后展示在网站</p>
        </div>
        <div class="pub-hero__badge">三级审核 · 规范发布</div>
      </div>
    </section>

    <main v-if="!checkingSubmission && submissionEnabled" class="pub-content">
      <div class="pub-shell submission-wrap">
        <div class="pub-card tips-card">
          <div class="tips-badge">投稿须知</div>
          <div class="tips-content">
            <div class="tips-title">投稿前请先了解</div>
            <ol class="tips-list">
              <li>
                观看
                <a class="tips-link" @click="showVideoTutorial">视频教程</a>
                学习如何提交素材
              </li>
              <li>素材内容将经过“学院 → 思政教学部 → 党办”三级审核，审核通过后才会展示在网站上</li>
            </ol>
          </div>
        </div>

        <div class="pub-card form-card">
          <div class="form-card-head">
            <div>
              <h2 class="form-title">在线提交课程思政素材</h2>
              <p class="form-subtitle">请依次完整填写以下信息，完善素材分类、简介与正文内容</p>
            </div>
            <span class="form-badge">素材投稿</span>
          </div>

          <el-form :model="form" label-position="top" class="submission-form">
            <section class="form-section">
              <div class="section-head">
                <span class="section-step">01</span>
                <div>
                  <h3>基本信息</h3>
                  <p>填写素材分类、编辑者、所属院系、来源与标题关键词</p>
                </div>
              </div>
              <div class="form-grid">
                <el-form-item label="素材分类：">
                  <el-cascader
                    v-model="thetype"
                    :options="webstore.categories"
                    @change="categoryhandleChange"
                    placeholder="请选择素材类型"
                  />
                </el-form-item>
                <el-form-item label="编辑者：">
                  <el-input
                    :disabled="!boolthetype"
                    v-model="form.author"
                    placeholder="请输入您的姓名"
                    @change="authorhandleChange"
                  />
                </el-form-item>
                <el-form-item label="所属院系：">
                  <el-select
                    :disabled="!boolauthor"
                    v-model="form.department"
                    placeholder="你所在院系(用于审核)"
                    @change="departmenthandleChange"
                  >
                    <el-option
                      v-for="item in webstore.departments"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                    />
                  </el-select>
                </el-form-item>
                <el-form-item label="素材来源：">
                  <el-input
                    :disabled="!booldepartment"
                    v-model="form.source"
                    placeholder="如：新华社、人民日报"
                    @change="sourcehandleChange"
                  />
                </el-form-item>
                <el-form-item label="素材标题：" class="span-2">
                  <el-input
                    :disabled="!boolsource"
                    v-model="form.title"
                    placeholder="请输入素材标题"
                    @change="titlehandleChange"
                  />
                </el-form-item>
                <el-form-item label="素材关键词：" class="span-2">
                  <el-input-tag
                    v-model="form.articlekey"
                    :disabled="!booltitle"
                    placeholder="按回车添加关键词，2-4 个字为宜"
                    :separator="','"
                    :allow-duplicate="true"
                    :max-tags="10"
                    :min-chars="2"
                    :max-chars="4"
                    @change="articlekeyhandleChange"
                  />
                </el-form-item>
                <el-form-item label="适用专业：">
                  <el-select
                    :disabled="!boolarticlekey"
                    v-model="form.applicablemajors"
                    placeholder="素材适用的专业"
                    @change="applicablemajorshandleChange"
                  >
                    <el-option
                      v-for="item in webstore.majors"
                      :key="item.value"
                      :label="item.label"
                      :value="item.value"
                    />
                  </el-select>
                </el-form-item>
              </div>
            </section>

            <section class="form-section">
              <div class="section-head">
                <span class="section-step">02</span>
                <div>
                  <h3>内容与附件</h3>
                  <p>上传视频（可选），填写内容简介并编辑素材正文</p>
                </div>
              </div>
              <el-form-item label="上传视频（可选）：">
                <el-upload
                  class="upload-demo video-uploader"
                  :http-request="uploadVideo"
                  :on-success="handleSuccess"
                  :on-error="handleError"
                  :data="{ typeone: form.typeone, typetwo: form.typetwo, typethree: form.typethree }"
                  accept="video/mp4"
                  list-type="text"
                  drag
                  :limit="1"
                  :on-exceed="handleExceed"
                  :disabled="!boolapplicablemajors"
                  :before-upload="beforeUpload"
                >
                  <el-icon class="el-icon--upload">
                    <UploadFilled />
                  </el-icon>
                  <div class="el-upload__text">拖拽文件到此处或<em>点击上传</em></div>
                  <template #tip>
                    仅支持 mp4 格式视频，文件大小不超过 1GB
                  </template>
                </el-upload>
              </el-form-item>
              <el-form-item label="内容简介：">
                <el-input
                  :disabled="!boolapplicablemajors"
                  v-model="form.contentkey"
                  :autosize="{ minRows: 4, maxRows: 6 }"
                  type="textarea"
                  class="content-textarea"
                  placeholder="请输入内容简介"
                />
              </el-form-item>
              <el-form-item label="正文内容：">
                <TEditor v-model="form.contents" />
              </el-form-item>
            </section>

            <div class="form-actions">
              <el-button :disabled="!boolsubmit" type="primary" round size="large" class="submit-btn" @click="submit">
                提交素材
              </el-button>
              <el-button type="danger" plain round size="large" class="reset-btn" @click="reset">重置内容</el-button>
            </div>
          </el-form>
        </div>
      </div>
    </main>

    <main v-else class="pub-content">
      <div class="pub-shell">
        <div v-if="checkingSubmission" class="pub-empty">正在检查在线投稿功能状态...</div>
        <div v-else class="pub-card submission-closed-card">
          <el-result icon="warning" title="在线投稿功能暂时关闭" sub-title="功能暂时关闭，需要联系思政部门！">
            <template #extra>
              <el-button type="primary" round @click="router.push('/')">返回首页</el-button>
            </template>
          </el-result>
        </div>
      </div>
    </main>

    <Footer></Footer>

    <el-dialog v-model="showCaptchaDialog" title="请输入验证码" width="400px" class="captcha-dialog" :close-on-click-modal="false">
      <div class="captcha-body">
        <img :src="captchaImg" alt="验证码" class="captcha-img" role="button" tabindex="0" @click="getCaptcha" @keydown.enter="getCaptcha" @keydown.space.prevent="getCaptcha" title="点击刷新验证码" />
        <el-input v-model="captchaText" maxlength="6" placeholder="请输入验证码" />
      </div>
      <template #footer>
        <el-button @click="showCaptchaDialog = false">取消</el-button>
        <el-button type="primary" @click="checkCaptchaAndSubmit">确认</el-button>
      </template>
    </el-dialog>

    <div v-if="isShowVideoTutorial" class="video-tutorial-overlay" @click.self="closeVideoTutorial">
      <div class="video-tutorial-dialog">
        <button class="tutorial-close" @click="closeVideoTutorial" aria-label="关闭视频教程">×</button>
        <div class="tutorial-player">
          <Vue3VideoPlay
            :src="baseUrl + '/static/uploads/videos/tutorial.mp4'"
            @error="handleVideoError"
            :controls="true"
            :autoplay="false"
            :loop="false"
            :muted="false"
            :preload="'auto'"
            :width="'100%'"
            :height="'100%'"
            :volume="1"
          ></Vue3VideoPlay>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
//引入组件
// 视频错误处理函数
const handleVideoError = (err) => {
  console.error('视频播放错误:', err);
  ElMessage.error('视频加载失败，请检查网络或视频文件是否存在');
  closeVideoTutorial();
}
  const showVideoTutorial = () => {
    isShowVideoTutorial.value = true;
  }

  const closeVideoTutorial = () => {
    isShowVideoTutorial.value = false;
  }

import { ref, watch, onMounted } from 'vue';
import { ElMessage, ElForm, ElCascader, ElFormItem, ElInput, ElButton, ElIcon, genFileId } from 'element-plus';
import 'element-plus/es/components/cascader/style/css'
import { useRouter } from 'vue-router';
import { webStore } from '@/stores/store';
import { predataStore } from '@/stores/predata';
import Header from '@/components/web/HeaderMenu.vue';
import TEditor from '@/components/web/TEditor.vue';
import Footer from '@/components/web/Footer.vue';
import { UploadFilled } from '@element-plus/icons-vue'
import { addnews, getsubmissionstatus } from '@/api/manage_api';

import axios from 'axios'
import { ElMessageBox, ElDialog } from 'element-plus'
import { Service } from '@/services/service'
import Vue3VideoPlay from 'vue3-video-play'

const router = useRouter()
//常用数据定义
const webstore = webStore();//pinia
const predata = predataStore();//pinia

const isShowVideoTutorial = ref(false)
const checkingSubmission = ref(true)
const submissionEnabled = ref(false)

const loadSubmissionStatus = async () => {
  checkingSubmission.value = true
  try {
    const res = await getsubmissionstatus()
    submissionEnabled.value = Boolean(
      res && res.code === 200 && res.data && res.data.submission_enabled
    )
  } catch {
    submissionEnabled.value = false
  } finally {
    checkingSubmission.value = false
  }
}

onMounted(loadSubmissionStatus)


//表单数据绑定
const form = ref({
  typeone: '',
  typetwo: '',
  typethree: '',
  title: '',
  articlekey: [],//素材关键词
  applicablemajors: '',//适用专业
  contentkey: '',//内容简介
  video_url: '',
  contents: '',
  author: '',
  source: '',
  department: '',//所属部门
});
//提交检测函数
const boolsubmit = ref(false);// 是否可以提交
const allowsubmit = () => {
  const requiredFields = { ...form.value };
  delete requiredFields.video_url;
  boolsubmit.value = Object.values(requiredFields).every(value => value !== '');
}

//监听form变化
watch(form, () => {
  allowsubmit();
}, { deep: true });


//素材分类组件
const boolthetype = ref(false);//是否选择了素材分类
const thetype = ref([]);//素材分类
const categoryhandleChange = (value) => {
  if (value.length == 3) {
    form.value.typeone = value[0];
    form.value.typetwo = value[1];
    form.value.typethree = value[2];
    boolthetype.value = true;
  }
}

//编辑者组件
const boolauthor = ref(false);// 是否填写了编辑者
const authorhandleChange = () => {
  //form.value.author = value;
  boolauthor.value = true;
}

//所属院系组件
const booldepartment = ref(false);// 是否填写了所属院系
const departmenthandleChange = () => {
  booldepartment.value = true;
}

//素材来源组件
const boolsource = ref(false);// 是否填写了素材来源
const sourcehandleChange = () => {
  boolsource.value = true;
}

//素材标题组件
const booltitle = ref(false);// 是否填写了素材标题
const titlehandleChange = () => {
  booltitle.value = true;
}

//素材关键词组件
const boolarticlekey = ref(false);// 是否填写了素材关键词
const articlekeyhandleChange = () => {
  boolarticlekey.value = true;
}

//适用专业组件
const boolapplicablemajors = ref(false);// 是否填写了适用专业
const applicablemajorshandleChange = () => {
  boolapplicablemajors.value = true;
}

//上传视频组件
const boolselectvideo = ref(false);// 是否选择了视频
const upload = ref()

const uploadVideo = (options) => {
  const { file, data, onSuccess, onError, onProgress } = options

  // 创建FormData对象
  const formData = new FormData()
  formData.append('file', file)

  // 添加额外数据
  if (data) {
    for (const key in data) {
      if (Object.prototype.hasOwnProperty.call(data, key)) {
        formData.append(key, data[key])
      }
    }
  }

  // 使用配置好的Service实例发送请求
  Service.post('/manage/uploadvideo', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    timeout: 600000, // 上传大文件时设置较长的超时时间
    onUploadProgress: (progressEvent) => {
      // 处理上传进度
      if (progressEvent.total) {
        const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total)
        if (onProgress) {
          onProgress({ percent })
        }
      }
    }
  })
    .then(response => {
      // 处理成功响应
      if (onSuccess) {
        onSuccess(response)
      }
    })
    .catch(error => {
      // 处理错误响应
      if (onError) {
        onError(error)
      }
    })
}

const handleExceed = (files) => {
  upload.value.clearFiles()
  const file = files[0]
  file.uid = genFileId()
  upload.value.handleStart(file)
}


const handleSuccess = (response) => {
  form.value.video_url = response.url
  ElMessageBox.alert('视频上传成功,重新上传会覆盖原来文件', '提示', {
    confirmButtonText: '知道了',
    type: 'success'
  })
}
const handleError = (error) => {
  // 显示更详细的错误信息，帮助定位问题
  if (error) {
    if (error.msg) {
      ElMessage.error(`上传失败: ${error.msg}`)
    } else if (error.response) {
      // 服务器返回了错误响应
      ElMessage.error(`上传失败: 服务器返回错误 - ${error.response.status || '未知状态码'}`)
    } else if (error.request) {
      // 请求已发送但没有收到响应
      ElMessage.error('上传失败: 服务器无响应，请检查网络连接')
    } else {
      // 其他错误
      ElMessage.error(`上传失败: ${error.message || '未知错误'}`)
    }
  } else {
    ElMessage.error('上传失败: 未知错误')
  }
  console.error('视频上传错误详情:', error)
}
//验证码

const showCaptchaDialog = ref(false)
const captchaImg = ref('')
const captchaId = ref('')
const captchaText = ref('')
const baseUrl = import.meta.env.VITE_API_BASE_URL
// 获取验证码图片和ID
const getCaptcha = async () => {
  try {
    const res = await axios.get(`${baseUrl}/v1/user/getcaptcha`, { responseType: 'blob' })
    captchaImg.value = URL.createObjectURL(res.data)
    captchaId.value = res.headers['x-captcha-id'] || res.headers['X-Captcha-Id']
    captchaText.value = ''
  } catch (error) {
    if (!error?.isGloballyNotified) ElMessage.error('获取验证码失败')
  }
}

//提交
const submit = async () => {
  await getCaptcha()
  showCaptchaDialog.value = true
}
//重置
const reset = () => {
  ElMessageBox.confirm(
    '确定要重置所有内容吗？',
    '提示',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  )
    .then(() => {
      clearinfo()
      ElMessage.success('重置成功')
    })
    .catch(() => {
      ElMessage.info('已取消重置')
    })
}

//重置信息,用于提交成功和重置
const clearinfo = () => {
  form.value = {
    title: '', // 素材标题
    articlekey: [], // 素材关键词
    applicablemajors: '', // 适用专业
    video_url: '', // 视频URL
    contents: '', // 素材内容
    typeone: '', // 一级分类
    typetwo: '', // 二级分类
    typethree: '', // 三级分类
    author: '', // 作者
    source: '', // 来源
    department: '', // 所属部门
  }
  // 重置所有验证状态
  boolauthor.value = false
  booldepartment.value = false
  boolsource.value = false
  booltitle.value = false
  boolarticlekey.value = false
  boolapplicablemajors.value = false
  boolselectvideo.value = false
  boolthetype.value = false
  boolsubmit.value = false
  thetype.value = []
}

const realSubmit = () => {
  addnews(form.value).then(res => {
    if (res.code == 200) {
      ElMessageBox.confirm('素材提交成功,审核通过才会展示在网站上', '恭喜你', {
        confirmButtonText: '预览素材',
        cancelButtonText: '返回首页',
        type: 'success',
        center: true,
        customClass: 'full-screen-dialog',
        showClose: false
      })
      .then(() => {
        predata.setData(form.value)
        router.push({
          path: '/previewarticle',
        })
        clearinfo()
      })
      .catch(() => {
        clearinfo()
        router.push('/')
      })

    } else {
      ElMessageBox.alert('提交失败,原因是:' + res.msg, '提示', {
        confirmButtonText: '知道了',
        type: 'error',
        center: true,
        customClass: 'full-screen-dialog'
      })
    }
  })
}

const checkCaptchaAndSubmit = async () => {
  try {
    const res = await axios.post(`${baseUrl}/v1/user/checkcaptcha`, {
      captcha_id: captchaId.value,
      captcha_text: captchaText.value
    })
    if (res.data.code === 200) {
      showCaptchaDialog.value = false
      realSubmit()
    } else {
      ElMessage.error(res.data.msg || '验证码错误')
      await getCaptcha() // 刷新验证码
    }
  } catch (error) {
    if (!error?.isGloballyNotified) ElMessage.error('验证码校验失败')
    await getCaptcha()
  }
}

const beforeUpload = (file) => {
  return new Promise((resolve, reject) => {
    // 检查文件类型
    if (!file.type.startsWith('video/')) {
      ElMessage.error('请选择视频文件')
      reject(false)
      return
    }

    // 检查文件大小 (1GB = 1024 * 1024 * 1024 bytes)
    const maxSize = 4*1024 * 1024 * 1024
    if (file.size > maxSize) {
      ElMessage.error('视频文件大小不能超过 4GB')
      reject(false)
      return
    }

    // 创建临时URL用于视频检测
    const videoUrl = URL.createObjectURL(file)
    const video = document.createElement('video')
    video.muted = true // 静音以避免自动播放限制
    video.preload = 'metadata' // 只加载元数据，不加载完整视频

    let hasVideoTrack = false
    // eslint-disable-next-line no-unused-vars
    let hasAudioTrack = false
    let isLoaded = false

        // 监听视频加载完成事件
    video.onloadedmetadata = () => {
      clearTimeout(timeout)
      isLoaded = true
      // 检查视频轨道
      if (video.videoWidth > 0 && video.videoHeight > 0) {
        hasVideoTrack = true
      }
      // 检查音频轨道
      if (video.duration > 0) {
        hasAudioTrack = true
      }

      // 清理临时URL
      URL.revokeObjectURL(videoUrl)

      // 判断视频是否可以正常播放
      if (!hasVideoTrack) {
        ElMessageBox.alert(
          '检测到该视频文件无法在网页上正常播放（可能只有音频没有画面），请重新选择其他视频文件。',
          '视频格式警告',
          {
            confirmButtonText: '知道了',
            type: 'warning',
            center: true
          }
        )
        reject(false)
      } else {
        // 视频可以正常播放，允许上传
        resolve(true)
      }
    }

    // 监听错误事件
    video.onerror = () => {
      clearTimeout(timeout)
      URL.revokeObjectURL(videoUrl)
      ElMessageBox.alert(
        '无法读取该视频文件，请检查文件格式是否正确或重新选择其他视频文件。',
        '视频读取错误',
        {
          confirmButtonText: '知道了',
          type: 'error',
          center: true
        }
      )
      reject(false)
    }

    // 设置超时处理
    const timeout = setTimeout(() => {
      if (!isLoaded) {
        URL.revokeObjectURL(videoUrl)
        ElMessageBox.alert(
          '视频文件检测超时，请检查文件是否损坏或重新选择其他视频文件。',
          '检测超时',
          {
            confirmButtonText: '知道了',
            type: 'warning',
            center: true
          }
        )
        reject(false)
      }
    }, 10000) // 10秒超时

    // 开始加载视频
    video.src = videoUrl
    video.load()
  })
}

</script>

<style scoped>
.submission-wrap {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.submission-closed-card {
  padding: 36px 20px;
}

.tips-card {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 20px 24px;
  background: linear-gradient(135deg, #fff8e9 0%, #fff1e2 100%);
  border-color: #f0dfc1;
}

.tips-badge {
  flex-shrink: 0;
  padding: 5px 14px;
  color: #fff6e7;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: 1px;
  background: linear-gradient(135deg, #b41620, #850b13);
  border-radius: 999px;
}

.tips-title {
  margin-bottom: 6px;
  color: #7c3b22;
  font-size: 15px;
  font-weight: 700;
}

.tips-list {
  padding-left: 20px;
  margin: 0;
  color: #7e6556;
  font-size: 14px;
  line-height: 1.9;
}

.tips-link {
  color: #b41620;
  font-weight: 600;
  text-decoration: underline;
  cursor: pointer;
}

.form-card {
  padding: 28px 32px 32px;
}

.form-card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding-bottom: 20px;
  margin-bottom: 24px;
  border-bottom: 1px dashed #eadbc5;
}

.form-title {
  margin: 0 0 6px;
  color: #7c1d20;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 25px;
  font-weight: 800;
  letter-spacing: 1px;
}

.form-subtitle {
  margin: 0;
  color: #a38a7c;
  font-size: 13px;
}

.form-badge {
  flex-shrink: 0;
  padding: 4px 12px;
  color: #a56732;
  font-size: 12px;
  background: #fff1df;
  border: 1px solid #f2d8b8;
  border-radius: 999px;
}

.submission-form {
  --el-color-primary: #b41620;
  --el-color-primary-light-3: #cf4a52;
  --el-color-primary-light-5: #de7b81;
  --el-color-primary-light-7: #ebadb1;
  --el-color-primary-light-8: #f2c5c8;
  --el-color-primary-light-9: #f9e7e8;
  --el-color-primary-dark-2: #8d1018;
}

.form-section + .form-section {
  padding-top: 26px;
  margin-top: 12px;
  border-top: 1px dashed #eadbc5;
}

.section-head {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 18px;
}

.section-step {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  color: #fff6e7;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 15px;
  font-weight: 700;
  background: linear-gradient(135deg, #c9232d, #8e0d16);
  border-radius: 12px;
  box-shadow: 0 5px 12px rgba(150, 20, 28, 0.2);
  flex-shrink: 0;
}

.section-head h3 {
  margin: 0 0 3px;
  color: #5b2524;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 18px;
  font-weight: 700;
}

.section-head p {
  margin: 0;
  color: #a38a7c;
  font-size: 12.5px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 20px;
}

.span-2 {
  grid-column: 1 / -1;
}

.submission-form :deep(.el-form-item) {
  margin-bottom: 19px;
}

.submission-form :deep(.el-form-item__label) {
  padding-bottom: 5px;
  color: #6b4a3d;
  font-size: 14px;
  font-weight: 600;
}

.submission-form :deep(.el-cascader),
.submission-form :deep(.el-select),
.submission-form :deep(.el-input),
.submission-form :deep(.el-input-tag) {
  width: 100%;
}

.submission-form :deep(.el-input__wrapper),
.submission-form :deep(.el-select__wrapper),
.submission-form :deep(.el-textarea__inner) {
  border-radius: 8px;
}

.submission-form :deep(.el-textarea__inner) {
  padding: 11px 13px;
  line-height: 1.8;
}

.video-uploader {
  width: 100%;
}

.video-uploader :deep(.el-upload) {
  width: 100%;
}

.video-uploader :deep(.el-upload-dragger) {
  width: 100%;
  padding: 28px 20px;
  background: #fffaf4;
  border: 1.5px dashed #d9bf99;
  border-radius: 12px;
  transition: border-color 0.2s, background 0.2s;
}

.video-uploader :deep(.el-upload-dragger:hover) {
  background: #fff5e8;
  border-color: #b41620;
}

.video-uploader :deep(.el-icon--upload) {
  margin-bottom: 8px;
  color: #b41620;
  font-size: 46px;
}

.video-uploader :deep(.el-upload__text) {
  color: #6d4c3e;
  font-size: 14px;
}

.video-uploader :deep(.el-upload__text em) {
  color: #b41620;
  font-style: normal;
  font-weight: 600;
}

.video-uploader :deep(.el-upload__tip) {
  margin-top: 7px;
  color: #9b8171;
  font-size: 12px;
}

.upload-demo :deep(.el-upload__input) {
  display: none;
}

.tinymce-box {
  width: 100%;
}

.tinymce-box :deep(.tox-tinymce) {
  overflow: hidden;
  border-color: #eadbc5 !important;
  border-radius: 10px !important;
}

.form-actions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding-top: 24px;
  margin-top: 10px;
  border-top: 1px dashed #eadbc5;
}

.submit-btn,
.reset-btn {
  width: 220px;
  height: 46px;
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 1px;
}

.submit-btn {
  border: none;
  background: linear-gradient(135deg, #c9232d 0%, #8f0d16 100%);
  box-shadow: 0 8px 18px rgba(150, 20, 28, 0.22);
}

.submit-btn:hover {
  background: linear-gradient(135deg, #d93640 0%, #a1121c 100%);
}

.captcha-body {
  display: flex;
  align-items: center;
  gap: 12px;
}

.captcha-img {
  height: 40px;
  cursor: pointer;
  border-radius: 6px;
}

.video-tutorial-overlay {
  position: fixed;
  inset: 0;
  z-index: 2000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
  background: rgba(20, 2, 4, 0.78);
  backdrop-filter: blur(4px);
}

.video-tutorial-dialog {
  position: relative;
  width: min(1100px, 100%);
  padding: 8px;
  background: #fffdf9;
  border: 1px solid #e7c78e;
  border-radius: 16px;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.4);
}

.tutorial-close {
  position: absolute;
  top: 14px;
  right: 14px;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  color: #fff;
  font-size: 22px;
  line-height: 1;
  cursor: pointer;
  background: rgba(90, 8, 13, 0.72);
  border: 1px solid rgba(255, 225, 165, 0.4);
  border-radius: 50%;
}

.tutorial-player {
  position: relative;
  width: 100%;
  overflow: hidden;
  aspect-ratio: 16 / 9;
  background: #000;
  border-radius: 10px;
}

.tutorial-player :deep(.vue3-video-player) {
  width: 100% !important;
  height: 100% !important;
}

@media (max-width: 900px) {
  .form-grid {
    grid-template-columns: 1fr;
  }

  .span-2 {
    grid-column: auto;
  }

  .form-card {
    padding: 22px 18px 24px;
  }
}

@media (max-width: 640px) {
  .tips-card {
    flex-direction: column;
    gap: 10px;
    padding: 16px 18px;
  }

  .form-card-head {
    flex-direction: column;
  }

  .form-title {
    font-size: 22px;
  }

  .form-actions {
    flex-direction: column;
    gap: 10px;
  }

  .submit-btn,
  .reset-btn {
    width: 100%;
    margin-left: 0 !important;
  }

  .captcha-body {
    flex-direction: column;
    align-items: stretch;
  }
}
</style>
