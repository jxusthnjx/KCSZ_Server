<template>
    <div>
        <el-card class="mgb20" shadow="hover">
            <template #header>
                <div class="content-title">系统主题</div>
            </template>
            <div class="theme-list mgb20">
                <div class="theme-item" role="button" tabindex="0" :aria-label="'切换主题：' + item.name" @click="setSystemTheme(item)" @keydown.enter="setSystemTheme(item)" @keydown.space.prevent="setSystemTheme(item)" v-for="item in system" :key="item.name"
                    :style="{ backgroundColor: item.color, color: '#fff' }">{{ item.name }}
                </div>
            </div>
            <div class="flex-center">
                <el-button @click="resetSystemTheme">重置主题</el-button>
            </div>
        </el-card>

    </div>
</template>

<script setup>
import { useSidebarStore } from '@/stores/sidebar';
import { useThemeStore } from '@/stores/theme'
const themeStore = useThemeStore();
const sidebar = useSidebarStore();

const resetTheme = () => {
    themeStore.resetTheme()
}
const resetHeader = () => {
    localStorage.removeItem('header-bg-color')
    localStorage.removeItem('header-text-color')
    location.reload()
}
const resetSidebar = () => {
    localStorage.removeItem('sidebar-bg-color')
    localStorage.removeItem('sidebar-text-color')
    location.reload()
}
const system = [
    {
        name: '默认',
        color: '#242f42'
    },
    {
        name: '健康',
        color: '#1ABC9C'
    },
    {
        name: '优雅',
        color: '#722ed1'
    },
    {
        name: '热情',
        color: '#f44336'
    },
    {
        name: '宁静',
        color: '#00bcd4'
    }
]
const setSystemTheme = (data) => {
    if (data.name === '默认') {
        resetSystemTheme()
    } else {
        themeStore.setHeaderBgColor(data.color)
        themeStore.setHeaderTextColor('#fff')
        sidebar.setBgColor('#fff')
        sidebar.setTextColor('#5b6e88')
        themeStore.setPropertyColor(data.color, 'primary')
    }
}
const resetSystemTheme = () => {
    resetTheme();
    resetHeader();
    resetSidebar();
}
</script>

<style scoped>
.theme-list {
    display: flex;
    justify-content: center;
}

.theme-item {
    margin-right: 20px;
    padding: 30px;
    border: 1px solid #dcdfe6;
    border-radius: 4px;
    text-align: center;
}

.theme-color {
    color: #787878;
    margin: 20px 0;
}
</style>
