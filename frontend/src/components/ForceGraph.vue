<template>
  <svg :width="width" :height="height" class="bg-slate-50 rounded-xl border border-slate-200">
    <g v-for="link in links" :key="link.id" stroke="#cbd5e1" stroke-width="1.2">
      <line :x1="link.x1" :y1="link.y1" :x2="link.x2" :y2="link.y2" />
    </g>
    <g v-for="node in nodes" :key="node.id">
      <circle
        :cx="node.x"
        :cy="node.y"
        :r="10"
        :fill="node.color"
        stroke="#0f172a"
        stroke-width="1"
      />
      <text :x="node.x + 12" :y="node.y + 4" font-size="11" fill="#0f172a">{{ node.label }}</text>
    </g>
  </svg>
</template>

<script setup lang="ts">
import { computed, watch, ref } from 'vue'

export interface GraphNode {
  id: string | number
  label: string
  group?: string
  color?: string
}

export interface GraphLink {
  id: string | number
  source: string | number
  target: string | number
}

const props = defineProps<{
  nodes: GraphNode[]
  links: GraphLink[]
  width?: number
  height?: number
}>()

const width = computed(() => props.width ?? 640)
const height = computed(() => props.height ?? 380)

const nodes = ref<{ id: string | number; x: number; y: number; label: string; color: string }[]>([])
const links = ref<{ id: string | number; x1: number; y1: number; x2: number; y2: number }[]>([])

const random = (seed: number) => {
  let x = Math.sin(seed) * 10000
  return x - Math.floor(x)
}

const compute = () => {
  const padding = 40
  const nodesOut = props.nodes.map((n, idx) => {
    const angle = (idx / Math.max(1, props.nodes.length)) * Math.PI * 2
    const r = Math.min(width.value, height.value) / 2 - padding
    return {
      id: n.id,
      x: width.value / 2 + r * Math.cos(angle + random(idx)),
      y: height.value / 2 + r * Math.sin(angle + random(idx + 1)),
      label: n.label,
      color: n.color || '#60a5fa',
    }
  })
  const nodeMap = Object.fromEntries(nodesOut.map((n) => [n.id, n]))
  const linksOut = props.links
    .map((l, idx) => {
      const s = nodeMap[l.source]
      const t = nodeMap[l.target]
      if (!s || !t) return null
      return { id: l.id ?? idx, x1: s.x, y1: s.y, x2: t.x, y2: t.y }
    })
    .filter(Boolean) as any[]
  nodes.value = nodesOut
  links.value = linksOut
}

watch(
  () => [props.nodes, props.links, width.value, height.value],
  () => compute(),
  { deep: true, immediate: true }
)
</script>
