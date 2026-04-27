<template>
  <el-container>
    <el-header class="header">
      <div class="logo">
        <el-icon :size="28" color="#409eff"><Dumbbell /></el-icon>
        <span class="logo-text">健身选课系统</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="header-menu"
        mode="horizontal"
        router
        background-color="transparent"
        text-color="#303133"
        active-text-color="#409eff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><HomeFilled /></el-icon>
          首页
        </el-menu-item>
        <el-menu-item index="/plans">
          <el-icon><Calendar /></el-icon>
          锻炼计划
        </el-menu-item>
        <el-menu-item index="/coaches">
          <el-icon><User /></el-icon>
          教练列表
        </el-menu-item>
        <el-menu-item index="/bookings">
          <el-icon><Document /></el-icon>
          我的预约
        </el-menu-item>
        <el-menu-item v-if="isCoach" index="/hall">
          <el-icon><OfficeBuilding /></el-icon>
          预约大厅
        </el-menu-item>
      </el-menu>
      <div class="user-info">
        <el-dropdown @command="handleCommand">
          <span class="dropdown-trigger">
            <el-avatar :size="32" icon="UserFilled" />
            <span class="user-name">{{ user?.name }}</span>
            <el-icon class="el-icon--right"><arrow-down /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">
                <el-icon><User /></el-icon>
                个人中心
              </el-dropdown-item>
              <el-dropdown-item command="logout" divided>
                <el-icon><SwitchButton /></el-icon>
                退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-header>
    <el-main class="main-content">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const user = computed(() => userStore.user)
const isCoach = computed(() => userStore.isCoach)

const activeMenu = computed(() => {
  if (route.path === '/dashboard') return '/dashboard'
  if (route.path.startsWith('/plans')) return '/plans'
  if (route.path.startsWith('/coaches')) return '/coaches'
  if (route.path === '/bookings') return '/bookings'
  if (route.path === '/hall') return '/hall'
  return route.path
})

const handleCommand = (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    userStore.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.header {
  display: flex;
  align-items: center;
  background-color: #fff;
  padding: 0 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  height: 60px;
}

.logo {
  display: flex;
  align-items: center;
  margin-right: 40px;
}

.logo-text {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin-left: 8px;
}

.header-menu {
  flex: 1;
  border-bottom: none;
}

.header-menu :deep(.el-menu-item) {
  border-bottom: none;
}

.user-info {
  margin-left: 20px;
}

.dropdown-trigger {
  display: flex;
  align-items: center;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.dropdown-trigger:hover {
  background-color: #f5f7fa;
}

.user-name {
  margin: 0 8px;
  font-size: 14px;
  color: #303133;
}
</style>
