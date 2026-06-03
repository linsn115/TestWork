<template>
  <div class="panel-grid">
    <div class="wide-panel stack">
      <ActionPanel title="需求筛选" copy="按项目和状态筛选需求列表。">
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
            <span class="field-label">需求状态</span>
            <select v-model="filterForm.status" class="control-select">
              <option value="">全部</option>
              <option value="DRAFT">草稿</option>
              <option value="CHANGED">已变更</option>
              <option value="CONFIRMED">已确认</option>
              <option value="PENDING_REVIEW">待评审</option>
            </select>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" @click="applyFilters">应用筛选</button>
          </div>
        </div>
      </ActionPanel>

      <DataTablePanel
        title="需求列表"
        copy="查看需求编号、标题、状态和当前版本。"
        :rows="tableRows"
        :columns="columns"
        row-key="requirement_id"
        :selected-value="selectedRequirementId"
        empty-text="当前筛选条件下没有需求。"
        @select="(row) => void selectRequirement(Number(row.requirement_id))"
      />
    </div>

    <div class="side-panel stack">
      <DetailPanel
        title="需求详情"
        copy="查看当前版本、负责人、评审状态和关联覆盖范围。"
        :entries="detailEntries"
      />
      <DetailPanel
        title="需求版本"
        copy="查看版本号、评审状态和基线标记。"
        :entries="versionEntries"
      />
      <DetailPanel
        title="关系摘要"
        copy="快速查看该需求下的评审、测试点、测试用例和交付影响。"
        :entries="relationEntries"
      />
      <DataTablePanel
        title="关联评审"
        copy="点击任意一条评审，跳到评审页并自动聚焦。"
        :rows="reviewRows"
        :columns="reviewColumns"
        row-key="review_task_id"
        :page-size="4"
        empty-text="该需求下暂无关联评审。"
        @select="(row) => void openReviewFromRow(Number(row.review_task_id))"
      />
      <DataTablePanel
        title="关联测试点"
        copy="点击任意测试点，跳到测试资产页并自动聚焦。"
        :rows="testPointRows"
        :columns="testPointColumns"
        row-key="test_point_id"
        :page-size="4"
        empty-text="该需求下暂无测试点。"
        @select="(row) => void openAssetsFromRow(Number(row.test_point_id))"
      />
      <DataTablePanel
        title="关联测试用例"
        copy="点击任意测试用例，跳到交付页并携带上下文。"
        :rows="testCaseRows"
        :columns="testCaseColumns"
        row-key="test_case_id"
        :page-size="4"
        empty-text="该需求下暂无测试用例。"
        @select="(row) => void openDeliveryFromRow(Number(row.test_case_id))"
      />
      <ActionPanel
        title="创建需求"
        copy="在当前工作台中直接创建一条新需求。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目</span>
            <select v-model.number="form.project_id" class="control-select">
              <option v-for="project in projectOptions" :key="project.value" :value="project.value">
                {{ project.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">发版</span>
            <select v-model.number="form.release_id" class="control-select">
              <option v-for="release in releaseOptions" :key="release.value" :value="release.value">
                {{ release.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">模块</span>
            <select v-model.number="form.module_id" class="control-select">
              <option v-for="module in moduleOptions" :key="module.value" :value="module.value">
                {{ module.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">需求编码</span>
            <input v-model="form.requirement_code" class="control" />
          </label>
          <label class="field">
            <span class="field-label">标题</span>
            <input v-model="form.title" class="control" />
          </label>
          <label class="field">
            <span class="field-label">优先级</span>
            <select v-model="form.priority" class="control-select">
              <option value="P0">P0</option>
              <option value="P1">P1</option>
              <option value="P2">P2</option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">内容</span>
            <textarea v-model="form.content" class="control-textarea"></textarea>
          </label>
          <label class="field">
            <span class="field-label">验收标准</span>
            <textarea v-model="form.acceptance_criteria" class="control-textarea"></textarea>
          </label>
          <label class="field">
            <span class="field-label">负责人</span>
            <select v-model.number="form.owner_id" class="control-select">
              <option v-for="owner in ownerOptions" :key="owner.user_id" :value="owner.user_id">
                {{ owner.display_name }} (#{{ owner.user_id }})
              </option>
            </select>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="submit">
              创建需求
            </button>
            <button class="button-secondary" type="button" @click="openRelatedReviews">打开关联评审</button>
            <button class="button-secondary" type="button" @click="openRelatedAssets">打开关联资产</button>
          </div>
        </div>
      </ActionPanel>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";

import ActionPanel from "@/components/ActionPanel.vue";
import DataTablePanel from "@/components/DataTablePanel.vue";
import DetailPanel from "@/components/DetailPanel.vue";
import {
  backendApi,
  type ModuleItem,
  type ReleaseItem,
  type RequirementDetail,
  type RequirementDrilldown,
  type RequirementVersionSummaryItem,
} from "@/lib/api";
import { firstInvalid, positiveNumber, requiredText } from "@/lib/validation";
import { useWorkspaceStore } from "@/stores/workspace";

const workspace = useWorkspaceStore();
const route = useRoute();
const router = useRouter();

const selectedRequirementId = ref<number | null>(null);
const selectedRequirement = ref<RequirementDetail | null>(null);
const selectedVersions = ref<RequirementVersionSummaryItem[]>([]);
const drilldown = ref<RequirementDrilldown | null>(null);
const releases = ref<ReleaseItem[]>([]);
const modules = ref<ModuleItem[]>([]);

const ownerOptions = computed(() => workspace.users);
const ownerNameById = computed(
  () =>
    new Map(
      workspace.users.map((item) => [
        item.user_id,
        `${item.display_name} (#${item.user_id})`,
      ]),
    ),
);

const projectOptions = computed(() =>
  workspace.projects.map((item) => ({
    value: item.project_id,
    label: `${item.project_code} / ${item.project_name}`,
  })),
);

const releaseOptions = computed(() =>
  releases.value.map((item) => ({
    value: item.release_id,
    label: `${item.release_code} / ${item.release_name}`,
  })),
);

const moduleOptions = computed(() =>
  modules.value.map((item) => ({
    value: item.module_id,
    label: `${item.module_code} / ${item.module_name}`,
  })),
);

const filterForm = reactive({
  project_id: 1,
  status: "",
});

const form = reactive({
  project_id: 1,
  release_id: 0,
  module_id: 0,
  requirement_code: "REQ-ATP-FE-001",
  title: "支持前端工作台操作流",
  content: "为项目、需求、评审、资产和交付页面提供统一的筛选、表格和钻取能力。",
  acceptance_criteria: "操作人员可以在前端工作台触发核心后端链路，并能跨页定位到关联记录。",
  priority: "P1",
  owner_id: 1,
});

const columns = [
  { key: "requirement_code", label: "需求编码", sortable: true },
  { key: "title", label: "标题", sortable: true },
  { key: "status", label: "状态", sortable: true },
  { key: "current_version_no", label: "当前版本", sortable: true },
  { key: "release_id", label: "发版 ID", sortable: true },
];

const reviewColumns = [
  { key: "review_task_id", label: "评审 ID", sortable: true },
  { key: "title", label: "标题", sortable: true },
  { key: "status", label: "状态", sortable: true },
  { key: "conclusion", label: "结论", sortable: true },
];

const testPointColumns = [
  { key: "test_point_id", label: "测试点 ID", sortable: true },
  { key: "title", label: "标题", sortable: true },
  { key: "status", label: "状态", sortable: true },
  { key: "coverage_type", label: "覆盖类型", sortable: true },
];

const testCaseColumns = [
  { key: "test_case_id", label: "用例 ID", sortable: true },
  { key: "title", label: "标题", sortable: true },
  { key: "status", label: "状态", sortable: true },
  { key: "framework_type", label: "框架类型", sortable: true },
];

const tableRows = computed(() =>
  workspace.requirements.map((item) => ({
    requirement_id: item.requirement_id,
    requirement_code: item.requirement_code,
    title: item.title,
    status: item.status,
    current_version_no: item.current_version_no,
    release_id: item.release_id ?? "-",
  })),
);

const reviewRows = computed(() =>
  (drilldown.value?.reviews ?? []).map((item) => ({
    review_task_id: item.review_task_id,
    title: item.title,
    status: item.status,
    conclusion: item.conclusion ?? "-",
  })),
);

const testPointRows = computed(() =>
  (drilldown.value?.test_points ?? []).map((item) => ({
    test_point_id: item.test_point_id,
    title: item.title,
    status: item.status,
    coverage_type: item.coverage_type,
  })),
);

const testCaseRows = computed(() =>
  (drilldown.value?.test_cases ?? []).map((item) => ({
    test_case_id: item.test_case_id,
    title: item.title,
    status: item.status,
    framework_type: item.framework_type,
  })),
);

const detailEntries = computed(() => {
  if (!selectedRequirement.value) {
    return [];
  }

  return [
    { label: "需求编码", value: selectedRequirement.value.requirement_code },
    { label: "项目 ID", value: selectedRequirement.value.project_id },
    { label: "当前版本", value: selectedRequirement.value.current_version_no },
    {
      label: "负责人",
      value: selectedRequirement.value.owner_id
        ? ownerNameById.value.get(selectedRequirement.value.owner_id) ?? `#${selectedRequirement.value.owner_id}`
        : "-",
    },
    { label: "评审状态", value: selectedRequirement.value.current_version.review_status },
    { label: "优先级", value: selectedRequirement.value.current_version.priority ?? "-" },
    { label: "标题", value: selectedRequirement.value.current_version.title },
  ];
});

const versionEntries = computed(() =>
  selectedVersions.value.map((item) => ({
    label: `版本 v${item.version_no}`,
    value: `${item.requirement_version_id} / ${item.review_status} / 基线 ${item.is_baseline ? "是" : "否"}`,
  })),
);

const relationEntries = computed(() => {
  if (!selectedRequirement.value) {
    return [];
  }

  return [
    {
      label: "测试覆盖",
      value: `测试点 ${selectedRequirement.value.relations.test_points} / 测试用例 ${selectedRequirement.value.relations.test_cases}`,
    },
    {
      label: "交付影响",
      value: `执行计划 ${selectedRequirement.value.relations.execution_plans} / 缺陷 ${selectedRequirement.value.relations.bugs} / 报告 ${selectedRequirement.value.relations.reports}`,
    },
    {
      label: "内容摘要",
      value: selectedRequirement.value.current_version.content,
    },
  ];
});

watch(
  () => form.project_id,
  () => {
    void loadProjectResources(form.project_id);
  },
);

onMounted(async () => {
  await workspace.loadUsers();
  if (!workspace.projects.length) {
    await workspace.bootstrap();
  }
  if (workspace.projects[0]) {
    filterForm.project_id = workspace.projects[0].project_id;
    form.project_id = workspace.projects[0].project_id;
  }
  if (workspace.users[0] && !ownerNameById.value.has(form.owner_id)) {
    form.owner_id = workspace.users[0].user_id;
  }
  await loadProjectResources(form.project_id);
  await syncFromRoute();
});

watch(
  () => [route.query.requirementId, route.query.projectId].join(":"),
  () => {
    void syncFromRoute();
  },
);

async function loadProjectResources(projectId: number) {
  if (!Number.isFinite(projectId) || projectId <= 0) {
    releases.value = [];
    modules.value = [];
    return;
  }
  const [releaseItems, moduleItems] = await Promise.all([
    backendApi.getProjectReleases(projectId),
    backendApi.getProjectModules(projectId),
  ]);
  releases.value = releaseItems;
  modules.value = moduleItems;
  if (releases.value[0]) {
    form.release_id = releases.value[0].release_id;
  }
  if (modules.value[0]) {
    form.module_id = modules.value[0].module_id;
  }
}

async function syncFromRoute() {
  const routeProjectId = route.query.projectId ? Number(route.query.projectId) : null;
  const routeRequirementId = route.query.requirementId ? Number(route.query.requirementId) : null;

  if (routeProjectId) {
    filterForm.project_id = routeProjectId;
    form.project_id = routeProjectId;
    await loadProjectResources(routeProjectId);
  }

  await applyFilters();

  const targetRequirementId = routeRequirementId ?? workspace.requirements[0]?.requirement_id ?? null;
  if (targetRequirementId) {
    await selectRequirement(targetRequirementId);
  }
}

async function applyFilters() {
  if (filterForm.project_id && (!Number.isFinite(filterForm.project_id) || filterForm.project_id <= 0)) {
    workspace.setActionFeedback("项目 ID 必须是大于 0 的数字", "error");
    return;
  }

  const result = await backendApi.getRequirements({
    project_id: filterForm.project_id || undefined,
    status: filterForm.status || undefined,
  });
  workspace.requirements = result.items;
}

async function submit() {
  const validation = firstInvalid(
    positiveNumber(form.project_id, "项目 ID"),
    positiveNumber(form.release_id, "发版 ID"),
    positiveNumber(form.module_id, "模块 ID"),
    requiredText(form.requirement_code, "需求编码"),
    requiredText(form.title, "标题"),
    requiredText(form.content, "内容"),
    requiredText(form.acceptance_criteria, "验收标准"),
    positiveNumber(form.owner_id, "负责人 ID"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善需求表单", "error");
    return;
  }

  const result = await workspace.createRequirement({ ...form });
  const createdId = extractEntityId(result, "requirement_id");
  if (createdId) {
    await applyFilters();
    await selectRequirement(createdId);
  }
}

async function selectRequirement(requirementId: number) {
  selectedRequirementId.value = requirementId;
  selectedRequirement.value = await backendApi.getRequirement(requirementId);
  selectedVersions.value = await backendApi.getRequirementVersions(requirementId);
  drilldown.value = await backendApi.getRequirementDrilldown(requirementId);
}

async function openRelatedReviews() {
  if (!selectedRequirementId.value) {
    return;
  }

  await router.push({
    name: "reviews",
    query: { requirementId: String(selectedRequirementId.value) },
  });
}

async function openRelatedAssets() {
  if (!selectedRequirementId.value) {
    return;
  }

  await router.push({
    name: "assets",
    query: { requirementId: String(selectedRequirementId.value) },
  });
}

async function openReviewFromRow(reviewTaskId: number) {
  if (!selectedRequirementId.value) {
    return;
  }

  await router.push({
    name: "reviews",
    query: {
      requirementId: String(selectedRequirementId.value),
      reviewTaskId: String(reviewTaskId),
    },
  });
}

async function openAssetsFromRow(testPointId: number) {
  if (!selectedRequirementId.value) {
    return;
  }

  await router.push({
    name: "assets",
    query: {
      requirementId: String(selectedRequirementId.value),
      testPointId: String(testPointId),
    },
  });
}

async function openDeliveryFromRow(testCaseId: number) {
  if (!selectedRequirementId.value) {
    return;
  }

  await router.push({
    name: "delivery",
    query: {
      requirementId: String(selectedRequirementId.value),
      testCaseId: String(testCaseId),
    },
  });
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
