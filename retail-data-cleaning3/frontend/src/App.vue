<template>
  <div class="app-container">
    <!-- Header -->
    <header class="app-header">
      <h1 class="app-title">零售交易数据清洗系统</h1>
      <p class="app-subtitle">Retail Transaction Data Cleaning System</p>
    </header>

    <!-- Upload Section -->
    <section class="section">
      <UploadSection @uploaded="onUploaded" />
    </section>

    <!-- Stats Chart -->
<!--    <section class="section">-->
<!--      <StatsChart :logs="logs" />-->
<!--    </section>-->

    <!-- Data Table -->
    <section class="section">
      <DataTable
        :data="tableData"
        :total="total"
        :page="currentPage"
        :per-page="perPage"
        :loading="dataLoading"
        @page-change="onPageChange"
      />
    </section>

    <!-- Log Table -->
    <section class="section">
      <LogTable :logs="logs" :loading="logsLoading" />
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import UploadSection from "./components/UploadSection.vue";
import StatsChart from "./components/StatsChart.vue";
import DataTable from "./components/DataTable.vue";
import LogTable from "./components/LogTable.vue";
import api from "./api/request";

// ── Data table state ──
const tableData = ref([]);
const total = ref(0);
const currentPage = ref(1);
const perPage = ref(20);
const dataLoading = ref(false);

// ── Logs state ──
const logs = ref([]);
const logsLoading = ref(false);

// ── Load functions ──
async function loadData(page = 1) {
  dataLoading.value = true;
  try {
    const res = await api.get("/data", {
      params: { page, per_page: perPage.value },
    });
    tableData.value = res.data.data || [];
    total.value = res.data.total || 0;
    currentPage.value = res.data.page || 1;
  } catch (e) {
    console.error("加载数据失败:", e);
  } finally {
    dataLoading.value = false;
  }
}

async function loadLogs() {
  logsLoading.value = true;
  try {
    const res = await api.get("/logs");
    logs.value = res.data || [];
  } catch (e) {
    console.error("加载日志失败:", e);
  } finally {
    logsLoading.value = false;
  }
}

async function loadAll() {
  await Promise.all([loadData(), loadLogs()]);
}

// ── Event handlers ──
function onUploaded(_result) {
  loadAll();
}

function onPageChange(page) {
  loadData(page);
}

// ── Initial load ──
onMounted(() => {
  loadAll();
});
</script>

<style>
/* Global reset */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
body {
  font-family: "Helvetica Neue", Helvetica, "PingFang SC", "Microsoft YaHei",
    Arial, sans-serif;
  background-color: #f5f7fa;
  color: #303133;
}
</style>

<style scoped>
.app-container {
  max-width: 1300px;
  margin: 0 auto;
  padding: 20px 24px 40px;
}

.app-header {
  text-align: center;
  padding: 32px 0 24px;
}

.app-title {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 8px;
}

.app-subtitle {
  font-size: 14px;
  color: #909399;
}

.section {
  margin-bottom: 20px;
}
</style>
