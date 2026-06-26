<template>
  <el-card shadow="hover">
    <template #header>
      <span class="card-title">异常统计图表</span>
    </template>
    <div
      v-if="hasData"
      ref="chartRef"
      class="chart-container"
    ></div>
    <el-empty v-else description="暂无清洗数据，请先上传 CSV 文件" />
  </el-card>
</template>

<script setup>
import { ref, computed, watch, onMounted, onUnmounted } from "vue";
import * as echarts from "echarts";

const props = defineProps({
  logs: { type: Array, default: () => [] },
});

const chartRef = ref(null);
let chartInstance = null;

const hasData = computed(() => props.logs && props.logs.length > 0);

function buildOption() {
  if (!props.logs || props.logs.length === 0) return {};

  const reversed = [...props.logs].reverse();
  const labels = reversed.map((_, i) => `批次 #${i + 1}`);
  const dupData = reversed.map((l) => l.duplicate_count || 0);
  const numData = reversed.map((l) => l.invalid_numeric_count || 0);
  const textData = reversed.map((l) => l.invalid_text_count || 0);

  return {
    tooltip: {
      trigger: "axis",
      axisPointer: { type: "shadow" },
    },
    legend: {
      data: ["重复ID", "异常数值", "异常文本"],
      top: 0,
    },
    grid: {
      left: "3%",
      right: "4%",
      bottom: "3%",
      top: 40,
      containLabel: true,
    },
    xAxis: {
      type: "category",
      data: labels,
      axisLabel: { rotate: 0 },
    },
    yAxis: {
      type: "value",
      minInterval: 1,
    },
    series: [
      {
        name: "重复ID",
        type: "bar",
        data: dupData,
        itemStyle: { color: "#e6a23c" },
      },
      {
        name: "异常数值",
        type: "bar",
        data: numData,
        itemStyle: { color: "#f56c6c" },
      },
      {
        name: "异常文本",
        type: "bar",
        data: textData,
        itemStyle: { color: "#909399" },
      },
    ],
  };
}

function updateChart() {
  if (!chartInstance) return;
  const option = buildOption();
  chartInstance.setOption(option, true);
}

onMounted(() => {
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value);
    updateChart();
  }
});

watch(
  () => props.logs,
  () => updateChart(),
  { deep: true }
);

onUnmounted(() => {
  chartInstance?.dispose();
});
</script>

<style scoped>
.card-title {
  font-size: 16px;
  font-weight: 600;
}
.chart-container {
  width: 100%;
  height: 320px;
}
</style>
