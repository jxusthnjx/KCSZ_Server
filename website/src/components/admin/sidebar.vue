<template>
    <div class="sidebar">
        <el-menu
            class="sidebar-el-menu"
            :default-active="activePath"
            :collapse="sidebar.collapse"
            :background-color="sidebar.bgColor"
            :text-color="sidebar.textColor"
            router
        >
            <template v-for="item in menuList" :key="item.id">
                <template v-if="item.children && item.children.length">
                    <el-sub-menu :index="item.path">
                        <template #title>
                            <el-icon>
                                <component :is="iconMap[item.icon]" />
                            </el-icon>
                            <span>{{ item.title }}</span>
                        </template>
                        <el-menu-item 
                            v-for="child in item.children" 
                            :key="child.id" 
                            :index="child.path"
                            @click="handleMenuClick(child.path)"
                        >
                            <el-icon>
                                <component :is="iconMap[child.icon]" />
                            </el-icon>
                            <span>{{ child.title }}</span>
                        </el-menu-item>
                    </el-sub-menu>
                </template>
                <template v-else>
                    <el-menu-item :index="item.path" @click="handleMenuClick(item.path)">
                        <el-icon>
                            <component :is="iconMap[item.icon]" />
                        </el-icon>
                        <span>{{ item.title }}</span>
                    </el-menu-item>
                </template>
            </template>
        </el-menu>
    </div>
</template>

<script setup>
import { computed } from 'vue';
import { useSidebarStore } from '@/stores/sidebar';
import { useRoute, useRouter } from 'vue-router';
import { webStore } from '@/stores/store';
import { 
    TrendCharts, 
    PictureFilled, 
    List, 
    UserFilled, 
    Tools,
    Edit,
    Document,
    Setting,
    User,
    WarnTriangleFilled,
    SuccessFilled,
    Film,
    Promotion,
    UploadFilled
} from '@element-plus/icons-vue'

const iconMap = {
    TrendCharts,
    PictureFilled,
    List,
    UserFilled,
    Tools,
    Edit,
    Document,
    Setting,
    User,
    WarnTriangleFilled,
    SuccessFilled,
    Film,
    Promotion,
    UploadFilled
}

const store = webStore();
const route = useRoute();
const router = useRouter();
const activePath = computed(() => route.path);
const menuList = computed(() => store.getMenuByRole(store.user.role));

const sidebar = useSidebarStore();

// 菜单点击跳转
const handleMenuClick = (path) => {
    if (path && path !== route.path) {
        router.push(path);
    }
};
</script>

<style scoped>
.sidebar {
    display: block;
    position: absolute;
    left: 0;
    top: 70px;
    bottom: 0;
    overflow-y: scroll;
}

.sidebar::-webkit-scrollbar {
    width: 0;
}

.sidebar-el-menu:not(.el-menu--collapse) {
    width: 250px;
}

.sidebar-el-menu {
    min-height: 100%;
}
</style>
