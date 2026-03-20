<template>
  <el-container class="layout-container">
    <el-aside :width="isCollapse ? '64px' : '200px'" class="sidebar">
      <div class="logo">
        <h1 v-if="!isCollapse">河北大学智脑</h1>
        <span v-else>智脑</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :router="true"
        background-color="#ffffff"
        text-color="#666666"
        active-text-color="#667eea"
      >
        <el-menu-item
          v-for="route in routes"
          :key="route.path"
          :index="'/' + route.path"
        >
          <el-icon><component :is="route.meta?.icon" /></el-icon>
          <template #title>{{ route.meta?.title }}</template>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-icon class="collapse-icon" @click="toggleCollapse">
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item>{{ currentRoute?.meta?.title }}</el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-badge :value="alertCount" :hidden="alertCount === 0" class="alert-badge">
            <el-icon :size="20"><Bell /></el-icon>
          </el-badge>
          <el-dropdown>
            <span class="user-info">
              <el-avatar :size="32">管</el-avatar>
              <span class="username">管理员</span>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item>个人中心</el-dropdown-item>
                <el-dropdown-item divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getAlerts } from '@/api/monitoring'

const route = useRoute()
const router = useRouter()

const isCollapse = ref(false)
const alertCount = ref(0)

const routes = computed(() => {
  return (router.options.routes[0].children || []).filter(r => !r.meta?.hidden)
})

const activeMenu = computed(() => {
  return '/' + route.path.split('/')[1]
})

const currentRoute = computed(() => {
  return routes.value.find(r => r.path === activeMenu.value.substring(1))
})

const toggleCollapse = () => {
  isCollapse.value = !isCollapse.value
}

const loadAlerts = async () => {
  try {
    const alerts = await getAlerts(false)
    alertCount.value = alerts.length
  } catch (error) {
    console.error('加载告警失败:', error)
  }
}

onMounted(() => {
  loadAlerts()
  // 每30秒刷新一次告警数量
  setInterval(loadAlerts, 30000)
})
</script>

<style scoped lang="scss">
.layout-container {
  height: 100vh;
}

.sidebar {
  background-color: #fff;
  border-right: 1px solid #e8e8e8;
  transition: width 0.3s;

  .logo {
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #1890ff;
    font-size: 20px;
    font-weight: bold;
    border-bottom: 1px solid #e8e8e8;

    h1 {
      margin: 0;
      font-size: 20px;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
  }

  .el-menu {
    border-right: none;
    background-color: #fff;

    .el-menu-item {
      &:hover {
        background-color: #f5f7fa !important;
        color: #667eea !important;
      }

      &.is-active {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        color: #667eea !important;
        border-right: 3px solid #667eea;
      }
    }
  }
}

.header {
  background: #fff;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;

  .header-left {
    display: flex;
    align-items: center;
    gap: 20px;

    .collapse-icon {
      font-size: 20px;
      cursor: pointer;
      transition: color 0.3s;

      &:hover {
        color: #1890ff;
      }
    }
  }

  .header-right {
    display: flex;
    align-items: center;
    gap: 20px;

    .alert-badge {
      cursor: pointer;
    }

    .user-info {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;

      .username {
        font-size: 14px;
      }
    }
  }
}

.main-content {
  background: #f5f7fa;
  padding: 20px;
  overflow-y: auto;
  overflow-x: hidden;
  
  // 自定义滚动条样式
  &::-webkit-scrollbar {
    width: 12px;
  }
  &::-webkit-scrollbar-track {
    background: #e8e8e8;
    border-radius: 6px;
  }
  &::-webkit-scrollbar-thumb {
    background: #b0b0b0;
    border-radius: 6px;
    &:hover {
      background: #a8a8a8;
    }
  }
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
