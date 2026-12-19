<template>
  <div class="admin-page dashboard-page">
    <div class="admin-hero is-purple">
      <div class="admin-hero__main">
        <div class="admin-hero__icon"><el-icon><DataAnalysis /></el-icon></div>
        <div>
          <h2 class="admin-hero__title">数据大屏</h2>
          <p class="admin-hero__desc">课程思政素材库运营数据总览，实时展示素材、审核、访问与分类分布情况</p>
        </div>
      </div>
      <div class="admin-hero__actions">
        <el-tag type="success" effect="plain" round>实时数据</el-tag>
      </div>
    </div>

    <div class="admin-stats dashboard-stats">
      <div class="admin-stat is-blue">
        <div class="admin-stat__icon"><el-icon><DocumentAdd /></el-icon></div>
        <div>
          <div class="admin-stat__label">今日新增数量</div>
          <countup class="admin-stat__value" :end="news_today_count" />
        </div>
      </div>
          <div class="admin-stat is-amber is-clickable" role="button" tabindex="0" aria-label="查看思政待审核素材" @click="router.push('/admin/audit')" @keydown.enter="router.push('/admin/audit')" @keydown.space.prevent="router.push('/admin/audit')">
        <div class="admin-stat__icon"><el-icon><Stamp /></el-icon></div>
        <div>
          <div class="admin-stat__label">系部待审核数量</div>
          <countup class="admin-stat__value" :end="department_notreviewer_count" />
        </div>
      </div>
          <div class="admin-stat is-green is-clickable" role="button" tabindex="0" aria-label="查看待审核素材" @click="router.push('/admin/audit')" @keydown.enter="router.push('/admin/audit')" @keydown.space.prevent="router.push('/admin/audit')">
        <div class="admin-stat__icon"><el-icon><CircleCheckFilled /></el-icon></div>
        <div>
          <div class="admin-stat__label">思政待审核数量</div>
          <countup class="admin-stat__value" :end="ideological_notreviewer_count" />
        </div>
      </div>
        <div class="admin-stat is-red is-clickable" role="button" tabindex="0" aria-label="查看党办待审核素材" @click="router.push('/admin/audit')" @keydown.enter="router.push('/admin/audit')" @keydown.space.prevent="router.push('/admin/audit')">
        <div class="admin-stat__icon"><el-icon><Flag /></el-icon></div>
        <div>
          <div class="admin-stat__label">党办待审核数量</div>
          <countup class="admin-stat__value" :end="party_notreviewer_count" />
        </div>
      </div>
      <div class="admin-stat is-teal">
        <div class="admin-stat__icon"><el-icon><Tickets /></el-icon></div>
        <div>
          <div class="admin-stat__label">素材总数量</div>
          <countup class="admin-stat__value" :end="totalcount" />
        </div>
      </div>
      <div class="admin-stat is-blue">
        <div class="admin-stat__icon"><el-icon><VideoCameraFilled /></el-icon></div>
        <div>
          <div class="admin-stat__label">视频总数量</div>
          <countup class="admin-stat__value" :end="video_count" />
        </div>
      </div>
      <div class="admin-stat is-amber">
        <div class="admin-stat__icon"><el-icon><View /></el-icon></div>
        <div>
          <div class="admin-stat__label">网站总访问量</div>
          <countup class="admin-stat__value" :end="view_count" />
        </div>
      </div>
      <div class="admin-stat is-purple">
        <div class="admin-stat__icon"><el-icon><Timer /></el-icon></div>
        <div>
          <div class="admin-stat__label">网站运行天数</div>
          <span ref="countupRef" class="admin-stat__value is-runtime">0 天 00:00:00</span>
        </div>
      </div>
    </div>

    <el-row :gutter="16" class="dashboard-row">
      <el-col :xs="24" :lg="12">
        <el-card shadow="never" class="admin-card chart-card">
          <div class="chart-head">
            <div class="chart-head__icon is-blue"><el-icon><DataAnalysis /></el-icon></div>
            <div>
              <div class="chart-title">素材类别分布-柱形图</div>
              <div class="chart-desc">课程思政一级分类素材总数量分布（未审核+已审核）</div>
            </div>
          </div>
          <v-chart class="chart" :option="type_option" autoresize />
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="12">
        <el-card shadow="never" class="admin-card chart-card">
          <div class="chart-head">
            <div class="chart-head__icon is-green"><el-icon><OfficeBuilding /></el-icon></div>
            <div>
              <div class="chart-title">各部门素材总数量-饼图</div>
              <div class="chart-desc">各二级学院素材总数量分布（未审核+已审核）</div>
            </div>
          </div>
          <v-chart class="chart" :option="department_option" autoresize />
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="dashboard-row">
      <el-col :xs="24" :lg="12">
        <el-card shadow="never" class="admin-card chart-card">
          <div class="chart-head">
            <div class="chart-head__icon is-amber"><el-icon><WarningFilled /></el-icon></div>
            <div>
              <div class="chart-title">部门未审核素材数量分组统计-饼图</div>
              <div class="chart-desc">各部门未审核素材数量分布</div>
            </div>
          </div>
          <v-chart class="chart" :option="department_notreview_group_option" autoresize />
        </el-card>
      </el-col>
      <el-col :xs="24" :lg="12">
        <el-card shadow="never" class="admin-card chart-card">
          <div class="chart-head">
            <div class="chart-head__icon is-red"><el-icon><Tickets /></el-icon></div>
            <div>
              <div class="chart-title">部门未审核素材数量分组统计-表格</div>
              <div class="chart-desc">各部门未审核素材数量分布</div>
            </div>
          </div>
          <el-table
            :data="deptNotReviewGroupData"
            class="dashboard-table"
            style="width: 100%"
            border
            stripe
            :header-cell-style="{ background: '#f7f9fc', color: '#606266', fontWeight: '600' }"
          >
            <el-table-column prop="department" label="部门" align="center" />
            <el-table-column prop="count" label="未审核素材数量" align="center">
              <template #default="scope">
                <span class="count-item" :class="{ highlight: scope.row.count > 10 }">
                  {{ scope.row.count }}
                </span>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="dashboard-row">
      <el-col :span="24">
        <el-card shadow="never" class="admin-card chart-card">
          <div class="chart-head">
            <div class="chart-head__icon is-purple"><el-icon><FolderOpened /></el-icon></div>
            <div>
              <div class="chart-title">二级分类素材数量分布-堆叠柱状图</div>
              <div class="chart-desc">各一级分类下二级分类素材数量构成（按数量排序，悬停查看明细）</div>
            </div>
          </div>
          <v-chart class="chart chart-tall" :option="typetwo_stack_option" autoresize />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { CircleCheckFilled, DataAnalysis, DocumentAdd, Flag, FolderOpened, OfficeBuilding, Stamp, Tickets, Timer, VideoCameraFilled, View, WarningFilled } from '@element-plus/icons-vue';
import { ref, onMounted, onUnmounted } from 'vue';
import countup from '@/components/admin/countup.vue';
import { getallcount, getvideo_count, get_view_count, get_typeone_count, getnews_today, get_department_count, getcountbydepartment_notreviewer, getcountbyideological_notreviewer, getcountbyparty_notreviewer, get_department_notreview_group, get_typetwo_group_count } from '@/api/count_api';
import { use } from 'echarts/core';
import { BarChart, PieChart } from 'echarts/charts';
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';
import VChart from 'vue-echarts';
import { useRouter } from 'vue-router';
use([CanvasRenderer, BarChart, PieChart, GridComponent, LegendComponent, TooltipComponent]);
//定义变量
const router = useRouter();
const totalcount = ref(0);
const video_count = ref(0);
const view_count = ref(0);
const department_notreviewer_count = ref(0);//系部待审核数量
const ideological_notreviewer_count = ref(0);//思政待审核数量
const party_notreviewer_count = ref(0);//党办待审核数量
const news_today_count = ref(0);//今天新增素材数量
const deptNotReviewGroupData = ref([]); // 定义为全局响应式变量

const getinfo = async () => {
  // 获取总数
  const totalRes = await getallcount();
  totalcount.value = totalRes.data.count;

  // 获取视频数
  const videoRes = await getvideo_count();
  video_count.value = videoRes.data.count;

  // 获取浏览量
  const viewRes = await get_view_count();
  view_count.value = viewRes.data.count;

  // 获取今天新增素材数量
  const newsRes = await getnews_today();
  news_today_count.value = newsRes.data.count;

  // 获取素材类别分布数据
  const typeRes = await get_typeone_count();
  if (typeRes.data && Array.isArray(typeRes.data)) {
    type_option.value.series[0].data = typeRes.data.map(item => ({
      name: item.typeone,
      value: item.count
    }));
  }

  // 获取二级分类素材数量数据,20250930
  const typetwoRes = await get_typetwo_group_count();
  if (typetwoRes.data && Array.isArray(typetwoRes.data)) {
    const grouped = typetwoRes.data.reduce((acc, { typeone, typetwo, count }) => {
      if (!acc[typeone]) acc[typeone] = [];
      acc[typeone].push({ typetwo, count });
      return acc;
    }, {});
    Object.values(grouped).forEach(arr => arr.sort((a, b) => b.count - a.count));

    // 按素材总数从高到低排列一级、二级分类，优先展示数量较多的分类
    const countOf = (item) => Number(item.count || 0);
    const typeoneNames = Object.keys(grouped).sort((a, b) => {
      const totalA = grouped[a].reduce((sum, item) => sum + countOf(item), 0);
      const totalB = grouped[b].reduce((sum, item) => sum + countOf(item), 0);
      return totalB - totalA;
    });
    const typetwoTotals = new Map();
    typetwoRes.data.forEach((item) => {
      typetwoTotals.set(item.typetwo, (typetwoTotals.get(item.typetwo) || 0) + countOf(item));
    });
    const typetwoNames = [...typetwoTotals.keys()].sort(
      (a, b) => (typetwoTotals.get(b) || 0) - (typetwoTotals.get(a) || 0)
    );

    // 横向堆叠柱状图的 y 轴为一级分类
    typetwo_stack_option.value.yAxis.data = typeoneNames;
    typetwo_stack_option.value.series = [];

    const palette = [
      '#4E79E8', '#3FAE8A', '#8B6FD6', '#E0953B', '#3BA1B5', '#D96B8A', '#5E8C61',
      '#B079D6', '#D47A45', '#4F9ED9', '#7D9C3E', '#C4587A', '#4FA49D', '#D9A53F',
      '#6A7FC4', '#B5654F', '#47966B', '#9C6BB5', '#D27C5F', '#3E8FA3', '#8F8059'
    ];

    // 为每个二级分类创建一个 series
    typetwoNames.forEach((typetwoName, index) => {
      const seriesData = typeoneNames.map(typeoneName => {
        const found = grouped[typeoneName]?.find(item => item.typetwo === typetwoName);
        return found ? countOf(found) : 0;
      });

      typetwo_stack_option.value.series.push({
        name: typetwoName,
        type: 'bar',
        stack: 'total',
        barWidth: 26,
        emphasis: { focus: 'series' },
        data: seriesData,
        label: {
          show: true,
          position: 'inside',
          formatter: function (params) {
            return params.value > 0 ? params.value : '';
          },
          fontSize: 11,
          fontWeight: 600,
          color: '#fff',
          textBorderColor: 'rgba(0,0,0,0.12)',
          textBorderWidth: 1
        },
        labelLayout: { hideOverlap: true },
        itemStyle: {
          color: palette[index % palette.length],
          borderColor: '#fff',
          borderWidth: 1,
          borderRadius: 3
        }
      });
    });
  }

  // 获取部门素材数量数据
  const deptRes = await get_department_count();
  if (deptRes.data && Array.isArray(deptRes.data)) {
    department_option.value.series[0].data = deptRes.data.map(item => ({
      name: item.department,
      value: item.count
    }));
  }

  // 获取部门未审核素材数量分组统计数据
  const deptNotReviewGroup = await get_department_notreview_group();
  if (deptNotReviewGroup.data && Array.isArray(deptNotReviewGroup.data)) {
    department_notreview_group_option.value.series[0].data = deptNotReviewGroup.data.map(item => ({
      name: item.department,
      value: item.count
    }));
    deptNotReviewGroupData.value = deptNotReviewGroup.data;
  }

  // 获取待审核数量
  const deptNotReviewRes = await getcountbydepartment_notreviewer();
  for (let i = 0; i < deptNotReviewRes.data.length; i++) {
    department_notreviewer_count.value += deptNotReviewRes.data[i].count;
  }

  const ideologicalRes = await getcountbyideological_notreviewer();
  ideological_notreviewer_count.value = ideologicalRes.data.count;

  const partyRes = await getcountbyparty_notreviewer();
  party_notreviewer_count.value = partyRes.data.count;
}

onMounted(() => {
  // 检查token是否存在
  const token = localStorage.getItem('token');
  if (!token) {
    router.push('/login');
    return;
  }

  // 更新计时器
  updateTimer();
  timer = setInterval(updateTimer, 1000);
  //获取信息
  getinfo();
})


onUnmounted(() => {
  clearInterval(timer);
})
//网站运行天数,正计时
const targetDate = new Date('2025-06-18T00:00:00'); // 目标日期
const countupRef = ref(null);
let timer;

// 计算时间差并返回格式化字符串（如 "123 天 12:34:56"）
const getFormattedTime = () => {
  const now = new Date();
  const diff = now - targetDate; // 毫秒差

  if (diff < 0) return "0 天 00:00:00"; // 如果目标日期未到

  // 计算天数、小时、分钟、秒
  const days = Math.floor(diff / (1000 * 60 * 60 * 24));
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
  const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
  const seconds = Math.floor((diff % (1000 * 60)) / 1000);

  // 格式化为 "天数 时:分:秒"
  return `${days} 天 ${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
};

// 更新计时器
const updateTimer = () => {
  if (!countupRef.value) return; // 确保 DOM 元素已经挂载
  countupRef.value.textContent = getFormattedTime();
};
///////////////////////////
//图表
const type_option = ref({
  tooltip: {
    trigger: 'axis',
    axisPointer: {
      type: 'shadow'
    }
  },
  xAxis: {
    type: 'category',
    data: [],
    axisLabel: {
      interval: 0,
      rotate: 30
    }
  },
  yAxis: {
    type: 'value',
    name: '数量'
  },
  series: [
    {
      name: '素材类别',
      type: 'bar',
      data: [],
      label: {
        show: true,
        position: 'top',
        formatter: '{b}: {c}',  // 修改为显示类别名称和总数量
        fontSize: 12,
        color: '#666'
      },
      itemStyle: {
        color: function (params) {
          // 定义渐变色数组
          const colorList = [
            ['#2d8cf0', '#5cadff'], // 蓝色渐变
            ['#19be6b', '#47cb89'], // 绿色渐变
            ['#ff9900', '#ffb84d'], // 橙色渐变
            ['#ed4014', '#ff6b6b'], // 红色渐变
            ['#9b26af', '#c15bdb'], // 紫色渐变
            ['#2db7f5', '#5cdbd3'], // 青色渐变
            ['#fbbd08', '#ffd666'], // 黄色渐变
            ['#909399', '#c0c4cc']  // 灰色渐变
          ];
          // 根据索引循环使用颜色
          return {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: colorList[params.dataIndex % colorList.length][0] },
              { offset: 1, color: colorList[params.dataIndex % colorList.length][1] }
            ]
          };
        }
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }
  ]
})

// 部门素材数量分组统计
const department_option = ref({
  tooltip: {
    trigger: 'item',
    formatter: '{a} <br/>{b}: {c} ({d}%)'
  },
  series: [
    {
      name: '部门',
      type: 'pie',
      radius: '50%',
      data: [],
      label: {
        show: true,
        position: 'outside',
        formatter: '{b}: {c} ({d}%)'
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }
  ]
})

// 部门未审核素材数量分组统计
const department_notreview_group_option = ref({
  tooltip: {
    trigger: 'item',
    formatter: '{a} <br/>{b}: {c} ({d}%)'
  },
  series: [
    {
      name: '部门',
      type: 'pie',
      radius: '50%',
      data: [],
      label: {
        show: true,
        position: 'outside',
        formatter: '{b}: {c} ({d}%)'
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowOffsetX: 0,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }
  ]
})

// 二级分类素材数量堆叠柱状图配置
const typetwo_stack_option = ref({
  animationDuration: 600,
  animationEasing: 'cubicOut',
  tooltip: {
    trigger: 'axis',
    axisPointer: {
      type: 'shadow',
      shadowStyle: { color: 'rgba(78, 121, 232, 0.06)' }
    },
    backgroundColor: 'rgba(255,255,255,0.98)',
    borderColor: '#e4e7ed',
    borderWidth: 1,
    padding: [10, 14],
    textStyle: { color: '#303133', fontSize: 13 },
    formatter: function (params) {
      if (!Array.isArray(params) || params.length === 0) return '';
      const items = params.filter((item) => Number(item.value) > 0);
      const total = items.reduce((sum, item) => sum + Number(item.value), 0);
      const lines = items.map(
        (item) =>
          `<div style="display:flex;justify-content:space-between;gap:24px;line-height:24px;">` +
          `<span>${item.marker}${item.seriesName}</span>` +
          `<span style="font-weight:600;">${item.value}</span>` +
          `</div>`
      );
      return (
        `<div style="min-width:180px;">` +
        `<div style="font-weight:700;margin-bottom:6px;color:#303133;">${params[0].name}</div>` +
        lines.join('') +
        `<div style="display:flex;justify-content:space-between;border-top:1px solid #ebeef5;margin-top:6px;padding-top:6px;font-weight:700;">` +
        `<span>合计</span><span>${total}</span></div></div>`
      );
    }
  },
  legend: {
    type: 'scroll',
    orient: 'horizontal',
    top: 0,
    left: 'center',
    icon: 'roundRect',
    itemWidth: 13,
    itemHeight: 8,
    itemGap: 14,
    pageIconColor: '#4E79E8',
    pageIconInactiveColor: '#c0c4cc',
    pageTextStyle: { color: '#909399' },
    textStyle: {
      color: '#606266',
      fontSize: 12
    }
  },
  grid: {
    left: '2%',
    right: '5%',
    bottom: '4%',
    containLabel: true,
    top: 58
  },
  xAxis: {
    type: 'value',
    name: '素材数量',
    nameTextStyle: { color: '#909399', fontSize: 12, padding: [0, 0, 8, 0] },
    axisLabel: { color: '#909399', fontSize: 12 },
    axisLine: { show: false },
    axisTick: { show: false },
    splitLine: { lineStyle: { type: 'dashed', color: '#ebeef5' } }
  },
  yAxis: {
    type: 'category',
    inverse: true,
    data: [],
    axisLine: { show: false },
    axisTick: { show: false },
    axisLabel: { color: '#606266', fontSize: 13, fontWeight: 500, margin: 14 }
  },
  series: []
})

//

</script>

<style scoped>
.dashboard-page {
  padding-bottom: 8px;
}

.dashboard-stats {
  margin-bottom: 16px;
}

.admin-stat.is-blue .admin-stat__value {
  color: #2f7bd9;
}

.dashboard-row {
  margin-bottom: 16px;
}

.chart-card {
  margin-bottom: 16px;
}

.chart-card :deep(.el-card__body) {
  padding: 20px 22px 12px;
}

.chart-head {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 14px;
}

.chart-head__icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  font-size: 20px;
  border-radius: 10px;
  flex-shrink: 0;
}

.chart-head__icon.is-blue {
  color: #409eff;
  background: #ecf5ff;
}

.chart-head__icon.is-green {
  color: #67c23a;
  background: #f0f9eb;
}

.chart-head__icon.is-amber {
  color: #e6a23c;
  background: #fdf6ec;
}

.chart-head__icon.is-red {
  color: #f56c6c;
  background: #fef0f0;
}

.chart-head__icon.is-purple {
  color: #8b6bb8;
  background: #f4f0ff;
}

.chart-title {
  margin-bottom: 3px;
  color: #303133;
  font-size: 16px;
  font-weight: 600;
}

.chart-desc {
  color: #909399;
  font-size: 13px;
}

.chart {
  width: 100%;
  height: 360px;
}

.chart-tall {
  height: 460px;
}

.is-runtime {
  display: inline-block;
  font-size: 21px;
  letter-spacing: 0.3px;
}

.dashboard-table {
  border-radius: 8px;
  overflow: hidden;
}

.count-item {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 38px;
  padding: 3px 12px;
  color: #606266;
  font-size: 14px;
  font-weight: 600;
  background: #f0f2f5;
  border-radius: 16px;
}

.count-item.highlight {
  color: #f56c6c;
  background: #fef0f0;
}

@media (max-width: 768px) {
  .chart {
    height: 300px;
  }

  .chart-tall {
    height: 420px;
  }

  .chart-head {
    align-items: flex-start;
  }
}
</style>
