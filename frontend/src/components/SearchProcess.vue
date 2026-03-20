<template>
  <div class="search-process-container">
    <div class="process-header">
      <div class="process-title">
        <el-icon class="process-icon" :class="{ rotating: loading }"><Loading v-if="loading" /><CircleCheck v-else /></el-icon>
        <span>{{ loading ? '正在检索中...' : '检索完成' }}</span>
      </div>
    </div>

    <div class="process-steps">
      <div 
        v-for="(step, index) in steps" 
        :key="index"
        class="process-step"
        :class="{
          'active': step.status === 'active',
          'completed': step.status === 'completed',
          'pending': step.status === 'pending'
        }"
      >
        <div class="step-indicator">
          <el-icon v-if="step.status === 'completed'" class="step-icon completed">
            <CircleCheck />
          </el-icon>
          <el-icon v-else-if="step.status === 'active'" class="step-icon active rotating">
            <Loading />
          </el-icon>
          <div v-else class="step-icon pending"></div>
        </div>
        
        <div class="step-content">
          <div class="step-title">{{ step.title }}</div>
          <div v-if="step.description" class="step-description">{{ step.description }}</div>
          <div v-if="step.details && step.details.length > 0" class="step-details">
            <div v-for="(detail, idx) in step.details" :key="idx" class="detail-item">
              <el-icon><Right /></el-icon>
              <span>{{ detail }}</span>
            </div>
          </div>
        </div>

        <div v-if="step.status === 'completed' && step.duration" class="step-duration">
          {{ step.duration }}ms
        </div>
      </div>
    </div>

    <div v-if="progress > 0" class="process-progress">
      <el-progress 
        :percentage="progress" 
        :stroke-width="8"
        :color="progressColor"
      />
      <div class="progress-text">{{ progressText }}</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { Loading, CircleCheck, Right } from '@element-plus/icons-vue'

export interface SearchStep {
  title: string
  description?: string
  details?: string[]
  status: 'pending' | 'active' | 'completed'
  duration?: number
}

const props = defineProps<{
  steps: SearchStep[]
  progress: number
  loading: boolean
  progressText?: string
}>()

const progressColor = computed(() => {
  if (props.progress < 30) return '#4285f4'
  if (props.progress < 70) return '#34a853'
  return '#fbbc04'
})
</script>

<style scoped>
/* 检索过程可视化 */
.search-process-container {
  margin: 20px 0;
  padding: 24px;
  background-color: var(--el-bg-color);
  border-radius: 12px;
  border: 1px solid var(--el-border-color-light);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.process-header {
  margin-bottom: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.process-title {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 18px;
  font-weight: 600;
  color: var(--el-text-color-primary);
}

.process-icon {
  font-size: 24px;
  color: var(--el-color-primary);
}

.process-steps {
  display: flex;
  flex-direction: column;
  gap: 20px;
  position: relative;
}

/* 连接线 */
.process-steps::before {
  content: '';
  position: absolute;
  top: 15px;
  bottom: 30px;
  left: 15px;
  width: 2px;
  background-color: var(--el-border-color-lighter);
  z-index: 0;
}

.process-step {
  display: flex;
  gap: 16px;
  position: relative;
  z-index: 1;
  transition: all 0.3s ease;
}

.step-indicator {
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: var(--el-bg-color);
  border-radius: 50%;
  border: 2px solid var(--el-border-color-light);
  margin-top: 2px;
}

.process-step.active .step-indicator {
  border-color: var(--el-color-primary);
  box-shadow: 0 0 0 4px var(--el-color-primary-light-9);
}

.process-step.completed .step-indicator {
  border-color: var(--el-color-success);
  background-color: var(--el-color-success-light-9);
}

.step-icon {
  font-size: 18px;
}

.step-icon.active {
  color: var(--el-color-primary);
}

.step-icon.completed {
  color: var(--el-color-success);
}

.step-icon.pending {
  width: 8px;
  height: 8px;
  background-color: var(--el-text-color-placeholder);
  border-radius: 50%;
}

.step-content {
  flex: 1;
}

.step-title {
  font-size: 16px;
  font-weight: 500;
  color: var(--el-text-color-regular);
  margin-bottom: 4px;
}

.process-step.active .step-title {
  color: var(--el-color-primary);
  font-weight: 600;
}

.process-step.completed .step-title {
  color: var(--el-text-color-primary);
}

.step-description {
  font-size: 14px;
  color: var(--el-text-color-secondary);
  margin-bottom: 8px;
}

.step-details {
  background-color: var(--el-fill-color-light);
  border-radius: 8px;
  padding: 12px;
  margin-top: 8px;
  border: 1px solid var(--el-border-color-lighter);
}

.detail-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  font-size: 13px;
  color: var(--el-text-color-regular);
  margin-bottom: 6px;
  line-height: 1.5;
}

.detail-item:last-child {
  margin-bottom: 0;
}

.detail-item .el-icon {
  margin-top: 3px;
  color: var(--el-text-color-secondary);
}

.step-duration {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  background-color: var(--el-fill-color);
  padding: 2px 8px;
  border-radius: 10px;
  height: fit-content;
  align-self: flex-start;
  white-space: nowrap;
}

.process-progress {
  margin-top: 24px;
  padding-top: 24px;
  border-top: 1px solid var(--el-border-color-lighter);
}

.progress-text {
  text-align: center;
  margin-top: 8px;
  font-size: 13px;
  color: var(--el-text-color-secondary);
}

.rotating {
  animation: rotate 1.5s linear infinite;
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>
