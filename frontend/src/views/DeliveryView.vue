<template>
  <div class="panel-grid">
    <div class="wide-panel stack">
      <ActionPanel title="交付筛选" copy="按项目、需求、发版和状态筛选执行、缺陷与报告。">
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目</span>
            <select v-model.number="filterForm.project_id" class="control-select">
              <option v-for="project in projectOptions" :key="project.value" :value="project.value">
                {{ project.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">需求</span>
            <select v-model.number="filterForm.requirement_id" class="control-select">
              <option v-for="option in requirementOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">发版</span>
            <select v-model.number="filterForm.release_id" class="control-select">
              <option v-for="release in releaseOptions" :key="release.value" :value="release.value">
                {{ release.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">执行状态</span>
            <select v-model="filterForm.status" class="control-select">
              <option value="">全部</option>
              <option value="PENDING">待执行</option>
              <option value="RUNNING">执行中</option>
              <option value="NEW">新建缺陷</option>
              <option value="PUBLISHED">已发布</option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">报告发布状态</span>
            <select v-model="filterForm.publish_status" class="control-select">
              <option value="">全部</option>
              <option value="PENDING_CONFIRM">待确认</option>
              <option value="PUBLISHED">已发布</option>
            </select>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" @click="applyFilters">应用筛选</button>
          </div>
        </div>
      </ActionPanel>

      <DataTablePanel
        title="执行与缺陷"
        copy="统一查看执行计划、执行任务和缺陷。"
        :rows="deliveryRows"
        :columns="deliveryColumns"
        row-key="row_key"
        :selected-value="selectedRowKey"
        empty-text="当前筛选条件下没有执行计划、执行任务或缺陷。"
        @select="(row) => void selectDeliveryItem(String(row.row_key))"
      />

      <ActionPanel
        title="创建执行计划"
        copy="基于测试用例版本创建执行计划。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目</span>
            <select v-model.number="planForm.project_id" class="control-select">
              <option v-for="project in projectOptions" :key="project.value" :value="project.value">
                {{ project.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">发版</span>
            <select v-model.number="planForm.release_id" class="control-select">
              <option v-for="release in releaseOptions" :key="release.value" :value="release.value">
                {{ release.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">环境</span>
            <select v-model.number="planForm.environment_id" class="control-select">
              <option v-for="environment in environmentOptions" :key="environment.value" :value="environment.value">
                {{ environment.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">计划名称</span>
            <input v-model="planForm.plan_name" class="control" />
          </label>
          <label class="field">
            <span class="field-label">范围标识</span>
            <select v-model="planForm.scope_ref" class="control-select">
              <option v-for="option in planScopeOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">测试用例版本</span>
            <select v-model.number="planForm.test_case_version_id" class="control-select">
              <option v-for="option in testCaseVersionOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="createPlan">
              创建执行计划
            </button>
          </div>
        </div>
      </ActionPanel>

      <ActionPanel
        title="自动建 Bug"
        copy="触发后端缺陷创建接口，并自动回填详情。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目</span>
            <select v-model.number="bugForm.project_id" class="control-select">
              <option v-for="project in projectOptions" :key="project.value" :value="project.value">
                {{ project.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">需求</span>
            <select v-model.number="bugForm.requirement_id" class="control-select">
              <option v-for="option in requirementOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">测试用例</span>
            <select v-model.number="bugForm.test_case_id" class="control-select">
              <option v-for="option in testCaseOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">标题</span>
            <input v-model="bugForm.title" class="control" />
          </label>
          <label class="field">
            <span class="field-label">严重级</span>
            <select v-model="bugForm.severity" class="control-select">
              <option value="CRITICAL">致命</option>
              <option value="MAJOR">严重</option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">描述</span>
            <textarea v-model="bugForm.description" class="control-textarea"></textarea>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="createBug">
              创建 Bug
            </button>
          </div>
        </div>
      </ActionPanel>
    </div>

    <div class="side-panel stack">
      <DetailPanel
        v-if="drilldownContextEntries.length"
        title="钻取上下文"
        copy="查看从评审或测试资产页面带入的定位信息。"
        :entries="drilldownContextEntries"
      />

      <DetailPanel
        title="执行计划详情"
        copy="查看选中执行计划的范围和关联用例版本。"
        :entries="selectedPlanEntries"
      />
      <DetailPanel
        title="缺陷详情"
        copy="查看选中缺陷的状态和同步信息。"
        :entries="selectedBugEntries"
      />

      <DataTablePanel
        title="测试报告"
        copy="查看报告类型、发布状态和结论等级。"
        :rows="reportRows"
        :columns="reportColumns"
        row-key="report_id"
        :selected-value="selectedReportId"
        empty-text="当前筛选条件下没有测试报告。"
        @select="(row) => void selectReportItem(Number(row.report_id))"
      />

      <ActionPanel
        title="生成报告"
        copy="生成新的发版或周期报告记录。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目</span>
            <select v-model.number="reportForm.project_id" class="control-select">
              <option v-for="project in projectOptions" :key="project.value" :value="project.value">
                {{ project.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">发版</span>
            <select v-model.number="reportForm.release_id" class="control-select">
              <option v-for="release in releaseOptions" :key="release.value" :value="release.value">
                {{ release.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">报告类型</span>
            <select v-model="reportForm.report_type" class="control-select">
              <option value="RELEASE">发版报告</option>
              <option value="CYCLE">周期报告</option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">范围标识</span>
            <select v-model="reportForm.scope_ref" class="control-select">
              <option v-for="option in reportScopeOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">结论等级</span>
            <select v-model="reportForm.conclusion_level" class="control-select">
              <option value="LOW_RISK">低风险</option>
              <option value="MEDIUM_RISK">中风险</option>
              <option value="HIGH_RISK">高风险</option>
            </select>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="createReport">
              生成报告
            </button>
          </div>
        </div>
      </ActionPanel>

      <DetailPanel
        title="报告详情"
        copy="查看选中报告的范围、结论和风险摘要。"
        :entries="selectedReportEntries"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useRoute } from "vue-router";

import ActionPanel from "@/components/ActionPanel.vue";
import DataTablePanel from "@/components/DataTablePanel.vue";
import DetailPanel from "@/components/DetailPanel.vue";
import {
  backendApi,
  type BugDetail,
  type EnvironmentItem,
  type ExecutionPlanDetail,
  type ReleaseItem,
  type ReportDetail,
} from "@/lib/api";
import { firstInvalid, positiveNumber, requiredText } from "@/lib/validation";
import { useWorkspaceStore } from "@/stores/workspace";

const workspace = useWorkspaceStore();
const route = useRoute();

const selectedRowKey = ref<string | null>(null);
const selectedReportId = ref<number | null>(null);
const selectedPlan = ref<ExecutionPlanDetail | null>(null);
const selectedBug = ref<BugDetail | null>(null);
const selectedReport = ref<ReportDetail | null>(null);
const selectedCaseVersions = ref<Array<{ test_case_version_id: number; title: string; status: string; framework_type: string }>>([]);
const releases = ref<ReleaseItem[]>([]);
const environments = ref<EnvironmentItem[]>([]);
const contextTestCaseId = ref<number | null>(null);
const contextTestCaseVersionId = ref<number | null>(null);
const contextReviewTaskId = ref<number | null>(null);
const contextReviewIssueId = ref<number | null>(null);

const filterForm = reactive({
  project_id: 1,
  requirement_id: 1,
  release_id: 0,
  status: "",
  publish_status: "",
});

const planForm = reactive({
  project_id: 1,
  release_id: 0,
  plan_name: "前端工作台回归计划",
  scope_type: "REQUIREMENT",
  scope_ref: "REQ-ATP-001",
  environment_id: 0,
  trigger_type: "MANUAL",
  framework_types: ["API"],
  test_case_version_id: 1,
});

const bugForm = reactive({
  project_id: 1,
  requirement_id: 1,
  test_case_id: 1,
  title: "前端链路触发回归失败",
  description: "工作台模拟执行失败后自动创建缺陷记录。",
  severity: "CRITICAL",
  external_system: "JIRA",
});

const reportForm = reactive({
  project_id: 1,
  release_id: 0,
  report_type: "RELEASE",
  scope_ref: "1.0.0",
  conclusion_level: "MEDIUM_RISK",
});

const deliveryColumns = [
  { key: "row_key", label: "标识", sortable: true },
  { key: "kind", label: "类型", sortable: true },
  { key: "title", label: "标题", sortable: true },
  { key: "status", label: "状态", sortable: true },
  { key: "meta", label: "补充信息" },
];

const reportColumns = [
  { key: "report_id", label: "报告 ID", sortable: true },
  { key: "report_no", label: "报告编号", sortable: true },
  { key: "report_type", label: "类型", sortable: true },
  { key: "publish_status", label: "发布状态", sortable: true },
  { key: "conclusion_level", label: "结论等级", sortable: true },
];

const projectOptions = computed(() =>
  workspace.projects.map((item) => ({
    value: item.project_id,
    label: `${item.project_code} / ${item.project_name}`,
  })),
);

const requirementOptions = computed(() =>
  workspace.requirements.map((item) => ({
    value: item.requirement_id,
    label: `${item.requirement_code} / ${item.title}`,
  })),
);

const releaseOptions = computed(() =>
  releases.value.map((item) => ({
    value: item.release_id,
    label: `${item.release_code} / ${item.release_name}`,
  })),
);

const environmentOptions = computed(() =>
  environments.value.map((item) => ({
    value: item.environment_id,
    label: `${item.env_code} / ${item.env_name}`,
  })),
);

const planScopeOptions = computed(() => {
  const selectedRequirement = workspace.requirements.find((item) => item.requirement_id === filterForm.requirement_id);
  const options = [];
  if (selectedRequirement) {
    options.push({
      value: selectedRequirement.requirement_code,
      label: `需求 / ${selectedRequirement.requirement_code}`,
    });
  }
  if (filterForm.release_id > 0) {
    options.push({
      value: String(filterForm.release_id),
      label: `发版 ID / ${filterForm.release_id}`,
    });
  }
  return options;
});

const reportScopeOptions = computed(() => {
  const selectedRelease = releases.value.find((item) => item.release_id === reportForm.release_id);
  const selectedRequirement = workspace.requirements.find((item) => item.requirement_id === filterForm.requirement_id);
  const options = [];
  if (selectedRelease) {
    options.push({
      value: selectedRelease.release_code,
      label: `发版 / ${selectedRelease.release_code}`,
    });
  }
  if (selectedRequirement) {
    options.push({
      value: selectedRequirement.requirement_code,
      label: `需求 / ${selectedRequirement.requirement_code}`,
    });
  }
  return options;
});

const testCaseOptions = computed(() =>
  workspace.testCases
    .filter((item) => item.requirement_id === bugForm.requirement_id)
    .map((item) => ({
      value: item.test_case_id,
      label: `${item.title} (#${item.test_case_id})`,
    })),
);

const testCaseVersionOptions = computed(() =>
  selectedCaseVersions.value.map((item) => ({
    value: item.test_case_version_id,
    label: `${item.title} (#${item.test_case_version_id})`,
  })),
);

const deliveryRows = computed(() => [
  ...workspace.executionPlans.map((item) => ({
    row_key: `plan-${item.execution_plan_id}`,
    kind: "执行计划",
    title: item.plan_name,
    status: item.status,
    meta: `触发 ${item.trigger_type} / 环境 ${item.environment_id}`,
  })),
  ...workspace.executionJobs.map((item) => ({
    row_key: `job-${item.execution_job_id}`,
    kind: "执行任务",
    title: `任务 #${item.execution_job_id}`,
    status: item.status,
    meta: `计划 ${item.execution_plan_id} / ${item.framework_type}`,
  })),
  ...workspace.bugs.map((item) => ({
    row_key: `bug-${item.bug_id}`,
    kind: "缺陷",
    title: item.title,
    status: item.status,
    meta: `${item.bug_no} / ${item.severity}`,
  })),
]);

const reportRows = computed(() =>
  workspace.reports.map((item) => ({
    report_id: item.report_id,
    report_no: item.report_no,
    report_type: item.report_type,
    publish_status: item.publish_status,
    conclusion_level: item.conclusion_level ?? "-",
  })),
);

const selectedPlanEntries = computed(() => {
  if (!selectedPlan.value) {
    return [];
  }

  return [
    { label: "计划编号", value: selectedPlan.value.plan_no },
    { label: "范围", value: `${selectedPlan.value.scope_type} / ${selectedPlan.value.scope_ref ?? "-"}` },
    { label: "框架", value: selectedPlan.value.framework_types.join(", ") || "-" },
    { label: "关联用例版本", value: selectedPlan.value.linked_case_version_ids.join(", ") || "-" },
  ];
});

const selectedBugEntries = computed(() => {
  if (!selectedBug.value) {
    return [];
  }

  return [
    { label: "缺陷编号", value: selectedBug.value.bug_no },
    { label: "需求 ID", value: selectedBug.value.requirement_id },
    { label: "状态", value: selectedBug.value.status },
    { label: "同步状态", value: selectedBug.value.sync_status },
    { label: "描述", value: selectedBug.value.description ?? "-" },
  ];
});

const selectedReportEntries = computed(() => {
  if (!selectedReport.value) {
    return [];
  }

  return [
    { label: "报告编号", value: selectedReport.value.report_no },
    { label: "范围", value: selectedReport.value.scope_ref ?? "-" },
    { label: "版本号", value: selectedReport.value.version_no },
    { label: "结论等级", value: selectedReport.value.conclusion_level ?? "-" },
    { label: "风险摘要", value: selectedReport.value.risk_summary ?? "-" },
  ];
});

const drilldownContextEntries = computed(() => {
  const entries: Array<{ label: string; value: string | number }> = [];

  if (filterForm.requirement_id) {
    entries.push({ label: "需求上下文", value: filterForm.requirement_id });
  }
  if (contextTestCaseId.value) {
    entries.push({ label: "测试用例", value: contextTestCaseId.value });
  }
  if (contextTestCaseVersionId.value) {
    entries.push({ label: "测试用例版本", value: contextTestCaseVersionId.value });
  }
  if (contextReviewTaskId.value) {
    entries.push({ label: "来源评审", value: contextReviewTaskId.value });
  }
  if (contextReviewIssueId.value) {
    entries.push({ label: "来源问题项", value: contextReviewIssueId.value });
  }

  return entries;
});

watch(
  () => filterForm.project_id,
  () => {
    void loadProjectResources(filterForm.project_id);
  },
);

watch(
  () => [filterForm.requirement_id, filterForm.release_id].join(":"),
  () => {
    if (planScopeOptions.value[0]) {
      planForm.scope_ref = planScopeOptions.value[0].value;
    }
    if (reportScopeOptions.value[0]) {
      reportForm.scope_ref = reportScopeOptions.value[0].value;
    }
  },
);

watch(
  () => bugForm.requirement_id,
  () => {
    const firstCase = testCaseOptions.value[0];
    if (firstCase) {
      bugForm.test_case_id = firstCase.value;
      void loadTestCaseVersions(firstCase.value);
    }
  },
);

watch(
  () => bugForm.test_case_id,
  (testCaseId) => {
    if (testCaseId > 0) {
      void loadTestCaseVersions(testCaseId);
    }
  },
);

onMounted(async () => {
  if (!workspace.requirements.length) {
    await workspace.bootstrap();
  }
  if (workspace.projects[0]) {
    filterForm.project_id = workspace.projects[0].project_id;
    planForm.project_id = workspace.projects[0].project_id;
    bugForm.project_id = workspace.projects[0].project_id;
    reportForm.project_id = workspace.projects[0].project_id;
  }
  await loadProjectResources(filterForm.project_id);
  await syncFromRoute();
});

watch(
  () =>
    [
      route.query.requirementId,
      route.query.executionPlanId,
      route.query.bugId,
      route.query.reportId,
      route.query.testCaseId,
      route.query.testCaseVersionId,
      route.query.reviewTaskId,
      route.query.reviewIssueId,
    ].join(":"),
  () => {
    void syncFromRoute();
  },
);

async function loadProjectResources(projectId: number) {
  if (!Number.isFinite(projectId) || projectId <= 0) {
    releases.value = [];
    environments.value = [];
    return;
  }
  const [releaseItems, environmentItems] = await Promise.all([
    backendApi.getProjectReleases(projectId),
    backendApi.getProjectEnvironments(projectId),
  ]);
  releases.value = releaseItems;
  environments.value = environmentItems;
  if (releases.value[0]) {
    filterForm.release_id = releases.value[0].release_id;
    planForm.release_id = releases.value[0].release_id;
    reportForm.release_id = releases.value[0].release_id;
  }
  if (environments.value[0]) {
    planForm.environment_id = environments.value[0].environment_id;
  }
  if (planScopeOptions.value[0]) {
    planForm.scope_ref = planScopeOptions.value[0].value;
  }
  if (reportScopeOptions.value[0]) {
    reportForm.scope_ref = reportScopeOptions.value[0].value;
  }
}

async function syncFromRoute() {
  const requirementId = route.query.requirementId ? Number(route.query.requirementId) : null;
  const executionPlanId = route.query.executionPlanId ? Number(route.query.executionPlanId) : null;
  const bugId = route.query.bugId ? Number(route.query.bugId) : null;
  const reportId = route.query.reportId ? Number(route.query.reportId) : null;
  const testCaseId = route.query.testCaseId ? Number(route.query.testCaseId) : null;
  const testCaseVersionId = route.query.testCaseVersionId ? Number(route.query.testCaseVersionId) : null;
  const reviewTaskId = route.query.reviewTaskId ? Number(route.query.reviewTaskId) : null;
  const reviewIssueId = route.query.reviewIssueId ? Number(route.query.reviewIssueId) : null;

  contextTestCaseId.value = testCaseId;
  contextTestCaseVersionId.value = testCaseVersionId;
  contextReviewTaskId.value = reviewTaskId;
  contextReviewIssueId.value = reviewIssueId;

  if (requirementId) {
    filterForm.requirement_id = requirementId;
    bugForm.requirement_id = requirementId;
  } else if (workspace.requirements[0]) {
    filterForm.requirement_id = workspace.requirements[0].requirement_id;
    bugForm.requirement_id = workspace.requirements[0].requirement_id;
  }
  if (testCaseId) {
    bugForm.test_case_id = testCaseId;
  }
  if (testCaseVersionId) {
    planForm.test_case_version_id = testCaseVersionId;
  }

  await applyFilters();
  await loadTestCaseVersions(bugForm.test_case_id);
  if (planScopeOptions.value[0]) {
    planForm.scope_ref = planScopeOptions.value[0].value;
  }
  if (reportScopeOptions.value[0]) {
    reportForm.scope_ref = reportScopeOptions.value[0].value;
  }

  if (executionPlanId) {
    await selectDeliveryItem(`plan-${executionPlanId}`);
    return;
  }
  if (bugId) {
    await selectDeliveryItem(`bug-${bugId}`);
    return;
  }
  if (reportId) {
    await selectReportItem(reportId);
    return;
  }

  if (workspace.executionPlans[0]) {
    await selectDeliveryItem(`plan-${workspace.executionPlans[0].execution_plan_id}`);
  } else if (workspace.bugs[0]) {
    await selectDeliveryItem(`bug-${workspace.bugs[0].bug_id}`);
  }

  if (workspace.reports[0]) {
    await selectReportItem(workspace.reports[0].report_id);
  }
}

async function loadTestCaseVersions(testCaseId: number) {
  if (!Number.isFinite(testCaseId) || testCaseId <= 0) {
    selectedCaseVersions.value = [];
    return;
  }

  selectedCaseVersions.value = await backendApi.getTestCaseVersions(testCaseId);
  if (selectedCaseVersions.value[0]) {
    planForm.test_case_version_id = selectedCaseVersions.value[0].test_case_version_id;
  }
}

async function applyFilters() {
  const validation = firstInvalid(
    positiveNumber(filterForm.project_id, "项目 ID"),
    positiveNumber(filterForm.requirement_id, "需求 ID"),
    positiveNumber(filterForm.release_id, "发版 ID"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善交付筛选条件", "error");
    return;
  }

  const projectId = filterForm.project_id || undefined;
  const requirementId = filterForm.requirement_id || undefined;
  const releaseId = filterForm.release_id || undefined;
  const status = filterForm.status || undefined;
  const publishStatus = filterForm.publish_status || undefined;

  const [plans, jobs, bugs, reports] = await Promise.all([
    backendApi.getExecutionPlans({ project_id: projectId, release_id: releaseId, status }),
    backendApi.getExecutionJobs({ project_id: projectId, execution_plan_id: undefined, status }),
    backendApi.getBugs({ project_id: projectId, requirement_id: requirementId, status }),
    backendApi.getReports({
      project_id: projectId,
      release_id: releaseId,
      publish_status: publishStatus,
    }),
  ]);

  workspace.executionPlans = plans.items;
  workspace.executionJobs = jobs.items;
  workspace.bugs = bugs.items;
  workspace.reports = reports.items;
}

async function selectDeliveryItem(rowKey: string) {
  selectedRowKey.value = rowKey;

  if (rowKey.startsWith("plan-")) {
    selectedPlan.value = await backendApi.getExecutionPlan(Number(rowKey.replace("plan-", "")));
    return;
  }

  if (rowKey.startsWith("bug-")) {
    selectedBug.value = await backendApi.getBug(Number(rowKey.replace("bug-", "")));
    return;
  }

  if (rowKey.startsWith("job-")) {
    const job = await backendApi.getExecutionJob(Number(rowKey.replace("job-", "")));
    selectedPlan.value = await backendApi.getExecutionPlan(job.execution_plan_id);
  }
}

async function selectReportItem(reportId: number) {
  selectedReportId.value = reportId;
  selectedReport.value = await backendApi.getReport(reportId);
}

async function createPlan() {
  const validation = firstInvalid(
    positiveNumber(planForm.project_id, "项目 ID"),
    positiveNumber(planForm.release_id, "发版 ID"),
    requiredText(planForm.plan_name, "计划名称"),
    requiredText(planForm.scope_ref, "范围标识"),
    positiveNumber(planForm.environment_id, "环境 ID"),
    positiveNumber(planForm.test_case_version_id, "测试用例版本 ID"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善执行计划表单", "error");
    return;
  }

  const result = await workspace.createExecutionPlan({
    project_id: planForm.project_id,
    release_id: planForm.release_id,
    plan_name: planForm.plan_name,
    scope_type: planForm.scope_type,
    scope_ref: planForm.scope_ref,
    environment_id: planForm.environment_id,
    trigger_type: planForm.trigger_type,
    framework_types: [...planForm.framework_types],
    test_case_version_ids: [planForm.test_case_version_id],
  });

  const createdId = extractEntityId(result, "execution_plan_id");
  if (createdId) {
    await applyFilters();
    await selectDeliveryItem(`plan-${createdId}`);
  }
}

async function createBug() {
  const validation = firstInvalid(
    positiveNumber(bugForm.project_id, "项目 ID"),
    positiveNumber(bugForm.requirement_id, "需求 ID"),
    positiveNumber(bugForm.test_case_id, "测试用例 ID"),
    requiredText(bugForm.title, "标题"),
    requiredText(bugForm.severity, "严重级"),
    requiredText(bugForm.description, "描述"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善 Bug 表单", "error");
    return;
  }

  const result = await workspace.createBug({ ...bugForm });
  const createdId = extractEntityId(result, "bug_id");
  if (createdId) {
    await applyFilters();
    await selectDeliveryItem(`bug-${createdId}`);
  }
}

async function createReport() {
  const validation = firstInvalid(
    positiveNumber(reportForm.project_id, "项目 ID"),
    positiveNumber(reportForm.release_id, "发版 ID"),
    requiredText(reportForm.report_type, "报告类型"),
    requiredText(reportForm.scope_ref, "范围标识"),
    requiredText(reportForm.conclusion_level, "结论等级"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善报告表单", "error");
    return;
  }

  const result = await workspace.createReport({ ...reportForm });
  const createdId = extractEntityId(result, "report_id");
  if (createdId) {
    await applyFilters();
    await selectReportItem(createdId);
  }
}

function extractEntityId(result: unknown, key: string) {
  if (result && typeof result === "object" && key in result) {
    const value = (result as Record<string, unknown>)[key];
    if (typeof value === "number") {
      return value;
    }
  }
  return null;
}
</script>
