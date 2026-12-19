<template>
  <Header :title="'编辑素材'"></Header>
  <div class="pub-page edit-article-page">
  <el-watermark :font="font" :content="['编辑素材', user]">
  <div class="container">
    <div class="detail-main" style="border: 1px solid #ccc;">
      <div class="mainbox">
        <!-- 新闻详细页内容 -->
        <div class="titbox">
          <h2 class="detail-h2">编辑素材</h2>
        </div>
        <!-- 正文部分开始 -->
        <div style="width: 100%; justify-content: left; align-items: center;">
          <el-form :model="form" label-width="auto" style="max-width: 1600px;">
            <el-form-item label="素材分类:">
              <el-cascader v-model="thetype" :options="categories" placeholder="请选择素材类型" @change="categoryhandleChange"
                style="width: 300px" />
            </el-form-item>
            <el-form-item label="编辑者:">
              <el-input v-model="form.author" style="max-width: 300px" placeholder="请输入您的姓名"
                >
              </el-input>
            </el-form-item>
            <el-form-item label="所属院系:">
              <el-select v-model="form.department" placeholder="你所在院系(用于审核)"
                style="width: 300px">
                <el-option v-for="item in webstore.departments" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
            <el-form-item label="素材来源:">
              <el-input v-model="form.source" style="max-width: 300px" placeholder="如:新华社、人民日报"
                >
              </el-input>
            </el-form-item>
            <el-form-item label="素材标题:">
              <el-input v-model="form.title" style="max-width: 1000px" placeholder="请输入素材标题"
                >
              </el-input>
            </el-form-item>
            <el-form-item label="素材关键词:">
              <el-input-tag
                v-model="form.articlekey"
                style="max-width: 1000px"
                placeholder="按回车添加关键词,2-4个字为宜"
                :separator="','"
                :allow-duplicate="true"
                :max-tags="10"
                :min-chars="2"
                :max-chars="4"
              />
            </el-form-item>
            <el-form-item label="适用专业:">
              <el-select v-model="form.applicablemajors" placeholder="素材适用的专业"
                style="width: 300px" >
                <el-option v-for="item in webstore.majors" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
            <el-form-item label="上传视频(可选):">
              <el-upload 
                class="upload-demo" 
                :action="baseUrl+'/v1/manage/uploadvideo'"
                :headers="uploadHeaders"
                :on-success="handleSuccess" 
                :on-error="handleError" 
                :data="{ 'typeone': form.typeone, 'typetwo': form.typetwo, 'typethree': form.typethree }"
                accept="video/mp4" 
                list-type="text"
                drag
                :limit="1"
                :on-exceed="handleExceed"
              >
                <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
                <div class="el-upload__text">
                  拖拽文件到此处或<em>点击上传</em>
                </div>
                <template #tip>
                  仅支持mp4格式视频,文件大小不超过1GB
                </template>
              </el-upload>
            </el-form-item>
            <el-form-item label="内容简介:">
              <el-input v-model="form.contentkey" style="width: 1000px" :autosize="{ minRows: 4, maxRows: 6 }"
                type="textarea" placeholder="请输入内容简介" />
            </el-form-item>
            <div v-if="true">
              <TEditor v-model="form.contents" />
            </div>
            <div style="justify-content: center; align-items: center; margin-top: 20px; display: flex; gap: 20px;">
              <el-button :disabled="!boolsubmit" type="success" round size="large" style="width: 200px;" @click="submit">
                提交更改
              </el-button>
            </div>
          </el-form>

        </div>
        
      </div>
    </div>
  </div>
</el-watermark>
<Footer></Footer>
  </div>
</template>

<script setup>
//引入组件
import { ref,watch,onMounted,reactive } from 'vue';
import { ElMessage, ElMessageBox, ElForm, ElCascader, ElFormItem, ElInput, ElButton, ElIcon, genFileId } from 'element-plus';
import 'element-plus/es/components/cascader/style/css'
import { useRoute } from 'vue-router';
import TEditor from '@/components/web/TEditor.vue';
import { UploadFilled } from '@element-plus/icons-vue'
import { updatearticlebyid, getnewsbyid_audit } from '@/api/manage_api'; 
import { webStore } from '@/stores/store';
import { ElWatermark } from 'element-plus'
import { getuserinfo } from '@/api/user_api';
import Header from '@/components/web/HeaderMenu.vue'
import Footer from '@/components/web/Footer.vue'
//常用数据定义
const route = useRoute();
const webstore = webStore();//pinia
const thetype = ref([]);//素材分类
const baseUrl = import.meta.env.VITE_API_BASE_URL
const uploadHeaders = {
  Authorization: 'Basic ' + btoa((localStorage.getItem('token') || '') + ':'),
}
//水印
const font = reactive({
  color: 'rgba(0, 0, 0, .15)',
})
// 1. 先声明 form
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

const user = ref('');
onMounted(() => {
  getnewsbyid_audit({id: route.params.id}).then(res => {
    if(res.code == 200){
      form.value = res.data
      thetype.value = [res.data.typeone, res.data.typetwo, res.data.typethree];
    }
    else{
      ElMessageBox.alert('获取素材失败,原因是:'+res.msg, '提示', {
        confirmButtonText: '知道了',
        type: 'error'
      })
    }
  })
  getuserinfo().then(res => {
    user.value = res.data.realname
  })
})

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

const categoryhandleChange = (value) => {
  if (value.length == 3) {
    form.value.typeone = value[0];
    form.value.typetwo = value[1];
    form.value.typethree = value[2];
  }
  
}


const upload = ref()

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
  ElMessage.error(error.msg)
}
//tinymce

//提交
const submit = () => {
  updatearticlebyid(form.value).then(res => {
    if(res.code == 200){
      ElMessageBox.confirm('素材更新成功,是否预览?', '提示', {
        confirmButtonText: '是',
        cancelButtonText: '否',
        type: 'success'
      }).then(() => {
        window.open(`/preview/${form.value.id}`, '_blank');
        window.close();
      }).catch(() => {
        window.close();
      })
    }else{
      ElMessageBox.alert('提交失败,原因是:'+res.msg, '提示', {
        confirmButtonText: '知道了',
        type: 'error'
      })
    }
  })
}

////素材分类

const categories=ref([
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
      ])
</script>

<style scoped>
.edit-article-page {
  padding-bottom: 1px;
}

.container {
  width: min(1180px, calc(100% - 32px));
  padding: 28px 0 50px;
  margin: 0 auto;
}

.detail-main {
  overflow: hidden;
  background: linear-gradient(180deg, #fffefb 0%, #fffaf5 100%);
  border: 1px solid #f0e2cf !important;
  border-radius: 18px;
  box-shadow: 0 8px 28px rgba(90, 22, 18, 0.055);
}

.mainbox {
  padding: 28px 32px 32px;
}

.titbox {
  padding-bottom: 16px;
  margin-bottom: 22px;
  border-bottom: 1px dashed #eadbc5;
}

.detail-h2 {
  margin: 0;
  color: #7c1d20;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 25px;
  font-weight: 800;
  letter-spacing: 1px;
}

:deep(.el-form-item__label) {
  color: #6b4a3d;
  font-weight: 600;
}

@media (max-width: 720px) {
  .mainbox {
    padding: 20px 16px 24px;
  }

  .container {
    width: calc(100% - 24px);
  }
}

.upload-demo :deep(.el-upload__input) {
  display: none;
}

.el-upload__tip {
  font-size: 12px;
  font-weight: lighter;
  color: #999;
}
</style>
