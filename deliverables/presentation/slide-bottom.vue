<script setup lang="ts">
import { computed } from 'vue'
import { useSlideContext } from '@slidev/client'

const { $slidev, $page, $frontmatter } = useSlideContext()

const configs = computed(() => $slidev.configs as Record<string, unknown>)

const course = computed(() => {
  const value = configs.value.course
  return typeof value === 'string' ? value : ''
})

const showLogo = computed(() => {
  const fm = $frontmatter as Record<string, unknown>
  return fm?.layout === 'cover' || $page.value === $slidev.nav.total
})
</script>

<template>
  <footer class="slide-footer">
    <span class="footer-course">{{ course }}</span>
    <img v-if="showLogo" src="/university-logo.svg" alt="Universität Klagenfurt" class="footer-logo">
    <span v-else class="footer-page">{{ $page }} / {{ $slidev.nav.total }}</span>
  </footer>
</template>

<style scoped>
.slide-footer {
  position: absolute;
  left: 3.5rem;
  right: 3.5rem;
  bottom: 1.25rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 0.75rem;
  color: #94a3b8;
  pointer-events: none;
  z-index: 10;
}

.footer-logo {
  height: 1.5rem;
  width: auto;
  opacity: 0.85;
}
</style>
