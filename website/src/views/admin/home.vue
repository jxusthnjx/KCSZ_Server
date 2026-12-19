<template>
  <div class="wrapper">
      <v-header />
      <v-sidebar />
      <div class="content-box" :class="{ 'content-collapse': sidebar.collapse }">
          <v-tabs></v-tabs>
          <div class="content">
              <router-view v-slot="{ Component }">
                  <transition name="move" mode="out-in">
                      <keep-alive :include="tabs.nameList">
                          <component :is="Component"></component>
                      </keep-alive>
                  </transition>
              </router-view>
          </div>
      </div>
  </div>
</template>
<script setup>
import { useSidebarStore } from '@/stores/sidebar';
import { useTabsStore } from '@/stores/tabs';
import { webStore } from '@/stores/store';
import { getuserinfo } from '@/api/user_api';
import vHeader from '@/components/admin/header.vue';
import vSidebar from '@/components/admin/sidebar.vue';
import vTabs from '@/components/admin/tabs.vue';
import { onMounted } from 'vue';

const sidebar = useSidebarStore();
const tabs = useTabsStore();
const store = webStore();

onMounted(async () => {
  const token = localStorage.getItem('token');
  if (token) {
    try {
      const userInfo = await getuserinfo();
      if (userInfo.code === 200) {
        store.setUser({
          username: userInfo.data.username || '',
          realname: userInfo.data.realname || '',
          department: userInfo.data.department || '',
          role: userInfo.data.role || ''
        });
      }
  } catch {
      localStorage.removeItem('token');
      store.clearUser();
    }
  }
});
</script>

<style scoped>
.wrapper {
  height: 100vh;
  overflow: hidden;
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
}
.content-box {
  position: absolute;
  left: 250px;
  right: 0;
  top: 70px;
  bottom: 0;
  padding-bottom: 30px;
  -webkit-transition: left 0.3s ease-in-out;
  transition: left 0.3s ease-in-out;
  background: #eef0fc;
  overflow: hidden;
}

.content {
  width: auto;
  height: 100%;
  padding: 20px;
  overflow-y: scroll;
  box-sizing: border-box;
}

.content::-webkit-scrollbar {
  width: 0;
}

.content-collapse {
  left: 65px;
}
</style>
