<template>
  <article class="toplist-card">
    <div class="toplist-head">
      <div class="toplist-title-wrap">
        <span class="title-spark">✦</span>
        <img :src="baseUrl + props.imageurl" class="toplist-image" :alt="props.articlekey || '专题'" />
      </div>
      <a class="more-link" :href="`/newslist?articlekey=${props.articlekey}`">
        更多
        <span>→</span>
      </a>
    </div>
    <div class="toplist-divider"></div>

    <el-skeleton :loading="loading" animated>
      <template #template>
        <el-skeleton-item
          v-for="(item, index) in 5"
          :key="index"
          variant="text"
          style="width: 100%; height: 24px; margin-bottom: 15px"
        />
      </template>
      <template #default>
        <ul v-if="items.length" class="toplist-list">
          <li v-for="(item, index) in items" :key="item.id" class="toplist-item">
            <span class="item-rank" :class="{ 'is-top': index < 3 }">
              {{ String(index + 1).padStart(2, '0') }}
            </span>
            <a
              class="item-title"
              :href="'/article/' + item.id"
              :title="item.title"
              target="_blank"
              rel="noopener"
            >
              {{ item.title }}
            </a>
          </li>
        </ul>
        <el-empty v-else description="暂无专题内容" :image-size="64" />
      </template>
    </el-skeleton>
  </article>
</template>

<script setup>
const props = defineProps({
  imageurl: {
    type: String,
    default: '',
  },
  articlekey: {
    type: String,
    default: '',
  },
  items: {
    type: Array,
    default: () => [],
  },
  loading: {
    type: Boolean,
    default: false,
  },
})

const baseUrl = import.meta.env.VITE_API_BASE_URL + '/static/uploads/indexsection/'
</script>

<style scoped>
.toplist-card {
  position: relative;
  display: flex;
  flex-direction: column;
  height: 100%;
  padding: 22px 24px 16px;
  overflow: hidden;
  background: linear-gradient(180deg, #fffefb 0%, #fffaf4 100%);
  border: 1px solid #f1e2cc;
  border-radius: 18px;
  box-shadow: 0 4px 18px rgba(100, 30, 20, 0.055);
  transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
}

.toplist-card::before {
  position: absolute;
  top: 22px;
  bottom: 22px;
  left: 0;
  width: 4px;
  content: '';
  background: linear-gradient(180deg, #c6202b, #e6b45d);
  border-radius: 0 4px 4px 0;
}

.toplist-card::after {
  position: absolute;
  right: 8px;
  bottom: -27px;
  content: '★';
  color: rgba(185, 35, 35, 0.035);
  font-family: Georgia, serif;
  font-size: 120px;
  line-height: 1;
  pointer-events: none;
}

.toplist-card:hover {
  border-color: #eac99b;
  box-shadow: 0 13px 28px rgba(130, 25, 25, 0.11);
  transform: translateY(-3px);
}

.toplist-head {
  position: relative;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.toplist-title-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.title-spark {
  color: #d3a04a;
  font-size: 12px;
  flex-shrink: 0;
}

.toplist-image {
  display: block;
  width: auto;
  height: 30px;
  max-width: 190px;
  object-fit: contain;
}

.more-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 5px 12px;
  color: #a2643f;
  font-size: 12px;
  text-decoration: none;
  white-space: nowrap;
  background: #fff3e5;
  border: 1px solid #f1d6b6;
  border-radius: 999px;
  flex-shrink: 0;
  transition: all 0.2s;
}

.more-link span {
  transition: transform 0.2s;
}

.more-link:hover {
  color: #fff;
  background: #b41620;
  border-color: #b41620;
}

.more-link:hover span {
  transform: translateX(2px);
}

.toplist-divider {
  height: 1px;
  margin: 14px 0 8px;
  background: repeating-linear-gradient(90deg, #ead8c1 0 6px, transparent 6px 12px);
}

.toplist-list {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  padding: 0;
  margin: 0;
  list-style: none;
}

.toplist-item {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 9px 0;
  border-bottom: 1px solid #f6ecdf;
}

.toplist-item:last-child {
  border-bottom: none;
}

.item-rank {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 27px;
  height: 24px;
  color: #a58a76;
  font-family: Georgia, 'Times New Roman', serif;
  font-size: 12px;
  font-weight: 700;
  background: #fbf2e6;
  border-radius: 7px;
  flex-shrink: 0;
}

.item-rank.is-top {
  color: #fff;
  background: linear-gradient(135deg, #c6202b, #8d0d16);
  box-shadow: 0 4px 10px rgba(160, 20, 28, 0.2);
}

.item-title {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  color: #3e2b28;
  font-size: 15px;
  line-height: 1.55;
  text-decoration: none;
  text-overflow: ellipsis;
  white-space: nowrap;
  transition: color 0.2s, transform 0.2s;
}

.item-title:hover {
  color: #b41620;
  transform: translateX(2px);
}

@media (max-width: 680px) {
  .toplist-card {
    padding: 18px 18px 12px;
  }

  .item-title {
    font-size: 14px;
  }
}
</style>
