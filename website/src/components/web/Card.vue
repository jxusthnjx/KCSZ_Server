<template>
  <section class="category-section">
    <div class="home-shell">
      <div class="category-heading">
        <div>
          <div class="heading-kicker">
            <span class="kicker-star">✦</span>
            <span>思政元素</span>
            <span class="kicker-star">✦</span>
          </div>
          <h2 class="heading-title">分类导航</h2>
        </div>
        <div class="heading-divider"></div>
        <p class="heading-desc">以六大核心素养为引领，探索丰富优质的课程思政资源</p>
      </div>

      <div class="category-grid">
        <a
          v-for="(item, index) in categories"
          :key="item.name"
          class="category-card"
          :href="item.path"
          target="_blank"
         rel="noopener noreferrer">
          <span class="category-index">{{ String(index + 1).padStart(2, '0') }}</span>
          <span class="category-icon">
            <el-icon><component :is="item.icon" /></el-icon>
          </span>
          <span class="category-name">{{ item.name }}</span>
          <span class="category-desc">{{ item.desc }}</span>
          <span class="category-arrow">探索 →</span>
        </a>
      </div>
    </div>
  </section>
</template>

<script setup>
import { Aim, Collection, Flag, Medal, Opportunity, Reading } from '@element-plus/icons-vue'

const categories = [
  { name: '国情观念', desc: '家国情怀 · 国情教育', icon: Flag, path: '/newslist?title=国情观念&newstype=typetwo' },
  { name: '职业操守', desc: '敬业守信 · 责任担当', icon: Medal, path: '/newslist?title=职业操守&newstype=typetwo' },
  { name: '明德修养', desc: '修身立德 · 品行涵养', icon: Reading, path: '/newslist?title=明德修养&newstype=typetwo' },
  { name: '人文精神', desc: '文化传承 · 人文关怀', icon: Collection, path: '/newslist?title=人文精神&newstype=typetwo' },
  { name: '精益求精', desc: '匠心筑梦 · 追求卓越', icon: Aim, path: '/newslist?title=精益求精&newstype=typetwo' },
  { name: '实践创新', desc: '知行合一 · 开拓创新', icon: Opportunity, path: '/newslist?title=实践创新&newstype=typetwo' },
]
</script>

<style scoped>
.home-shell {
  width: min(1220px, calc(100% - 32px));
  margin: 0 auto;
}

.category-section {
  position: relative;
  padding: 44px 0 14px;
}

.category-heading {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 24px;
}

.heading-kicker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 7px;
  color: #b08748;
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 3px;
}

.kicker-star {
  color: #cf9a45;
  font-size: 10px;
}

.heading-title {
  margin: 0;
  color: #5b1516;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 27px;
  font-weight: 800;
  letter-spacing: 3px;
}

.heading-divider {
  width: 1px;
  height: 42px;
  background: linear-gradient(to bottom, transparent, #e0bf86, transparent);
}

.heading-desc {
  margin: 0;
  color: #9a7e70;
  font-size: 14px;
  letter-spacing: 0.5px;
}

.category-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 16px;
}

.category-card {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
  min-height: 194px;
  padding: 25px 12px 18px;
  overflow: hidden;
  color: inherit;
  text-align: center;
  text-decoration: none;
  background: linear-gradient(180deg, #fffefb 0%, #fff8ef 100%);
  border: 1px solid #f0e1cc;
  border-radius: 16px;
  box-shadow: 0 4px 16px rgba(110, 25, 20, 0.05);
  transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease;
}

.category-card::before {
  position: absolute;
  top: 0;
  right: 24%;
  left: 24%;
  height: 3px;
  content: '';
  background: linear-gradient(90deg, transparent, #d5a24f, transparent);
  border-radius: 0 0 4px 4px;
  opacity: 0.72;
  transition: right 0.28s ease, left 0.28s ease, opacity 0.28s ease;
}

.category-card::after {
  position: absolute;
  top: -48px;
  right: -44px;
  width: 110px;
  height: 110px;
  content: '';
  background: radial-gradient(circle, rgba(211, 154, 68, 0.13), transparent 68%);
  border-radius: 50%;
  transition: transform 0.35s ease;
}

.category-card:hover {
  border-color: #e4bd7a;
  box-shadow: 0 15px 32px rgba(155, 25, 29, 0.15);
  transform: translateY(-6px);
}

.category-card:hover::before {
  right: 12%;
  left: 12%;
  opacity: 1;
}

.category-card:hover::after {
  transform: scale(1.25);
}

.category-index {
  position: absolute;
  top: 11px;
  right: 14px;
  color: rgba(143, 32, 36, 0.13);
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 24px;
  font-weight: 700;
  line-height: 1;
  letter-spacing: -1px;
}

.category-icon {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 70px;
  height: 70px;
  margin-bottom: 15px;
  color: #fff6e7;
  font-size: 33px;
  background: linear-gradient(135deg, #c9232d 0%, #960d17 60%, #73080e 100%);
  border-radius: 22px;
  box-shadow: 0 10px 22px rgba(152, 16, 24, 0.26);
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.category-icon::after {
  position: absolute;
  inset: 4px;
  content: '';
  border: 1px solid rgba(255, 224, 164, 0.3);
  border-radius: 18px;
}

.category-card:hover .category-icon {
  box-shadow: 0 13px 27px rgba(152, 16, 24, 0.34);
  transform: scale(1.06) rotate(-3deg);
}

.category-name {
  margin-bottom: 5px;
  color: #492321;
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif;
  font-size: 19px;
  font-weight: 700;
  letter-spacing: 2px;
}

.category-desc {
  color: #a38574;
  font-size: 12px;
  letter-spacing: 0.5px;
}

.category-arrow {
  margin-top: 10px;
  color: #b6894d;
  font-size: 12px;
  opacity: 0;
  transform: translateY(-4px);
  transition: opacity 0.25s ease, transform 0.25s ease;
}

.category-card:hover .category-arrow {
  opacity: 1;
  transform: translateY(0);
}

@media (max-width: 1100px) {
  .category-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
  }
}

@media (max-width: 680px) {
  .category-section {
    padding-top: 32px;
  }

  .category-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 8px;
    margin-bottom: 18px;
  }

  .heading-divider {
    display: none;
  }

  .category-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .category-card {
    min-height: 176px;
    padding-top: 22px;
  }

  .category-icon {
    width: 62px;
    height: 62px;
    font-size: 29px;
  }
}
</style>
