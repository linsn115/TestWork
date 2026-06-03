<template>
  <div class="panel-grid">
    <div class="wide-panel stack">
      <ActionPanel title="评审筛选" copy="按项目和需求筛选评审任务。">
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
          <div class="action-row">
            <button class="button-primary" type="button" @click="applyFilters">应用筛选</button>
          </div>
        </div>
      </ActionPanel>

      <DataTablePanel
        title="评审任务"
        copy="查看评审范围、状态和当前结论。"
        :rows="tableRows"
        :columns="columns"
        row-key="review_task_id"
        :selected-value="selectedReviewId"
        empty-text="当前筛选条件下没有评审任务。"
        @select="(row) => void selectReview(Number(row.review_task_id))"
      />
    </div>

    <div class="side-panel stack">
      <DetailPanel
        title="评审详情"
        copy="查看参与人、评论数和问题数。"
        :entries="detailEntries"
      />
      <DataTablePanel
        title="评审评论"
        copy="点击评论可回到对应需求上下文。"
        :rows="commentRows"
        :columns="commentColumns"
        row-key="review_comment_id"
        :page-size="4"
        empty-text="当前评审暂无评论。"
        @select="(row) => void openRequirementFromComment(Number(row.review_comment_id))"
      />
      <DataTablePanel
        title="问题项"
        copy="点击问题项可继续定位到关联测试资产。"
        :rows="issueRows"
        :columns="issueColumns"
        row-key="review_issue_id"
        :page-size="4"
        empty-text="当前评审暂无问题项。"
        @select="(row) => void openAssetsFromIssue(Number(row.review_issue_id))"
      />
      <ActionPanel
        title="发起评审"
        copy="针对指定需求版本创建一条评审任务。"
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
            <span class="field-label">需求</span>
            <select v-model.number="form.requirement_id" class="control-select">
              <option v-for="option in formRequirementOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">需求版本</span>
            <select v-model.number="form.requirement_version_id" class="control-select">
              <option v-for="option in requirementVersionOptions" :key="option.value" :value="option.value">
                {{ option.label }}
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">评审标题</span>
            <input v-model="form.title" class="control" />
          </label>
          <label class="field">
            <span class="field-label">参与人</span>
            <select v-model="selectedParticipantIds" class="control-select" multiple>
              <option v-for="user in participantOptions" :key="user.user_id" :value="String(user.user_id)">
                {{ user.display_name }} (#{{ user.user_id }})
              </option>
            </select>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="submit">
              发起评审
            </button>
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
import { backendApi, type ReviewDrilldown, type RequirementVersionSummaryItem } from "@/lib/api";
import { firstInvalid, nonEmptyNumberList, positiveNumber, requiredText } from "@/lib/validation";
import { useWorkspaceStore } from "@/stores/workspace";

const workspace = useWorkspaceStore();
const route = useRoute();
const router = useRouter();

const selectedReviewId = ref<number | null>(null);
const selectedReview = ref<ReviewDrilldown | null>(null);
const requirementVersions = ref<RequirementVersionSummaryItem[]>([]);

const participantOptions = computed(() => workspace.users);
const participantNameById = computed(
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

const requirementOptions = computed(() =>
  workspace.requirements.map((item) => ({
    value: item.requirement_id,
    label: `${item.requirement_code} / ${item.title}`,
  })),
);

const formRequirementOptions = computed(() =>
  workspace.requirements.map((item) => ({
    value: item.requirement_id,
    label: `${item.requirement_code} / ${item.title}`,
  })),
);

const requirementVersionOptions = computed(() =>
  requirementVersions.value.map((item) => ({
    value: item.requirement_version_id,
    label: `v${item.version_no} / ${item.review_status} (#${item.requirement_version_id})`,
  })),
);

const filterForm = reactive({
  project_id: 1,
  requirement_id: 1,
});

const form = reactive({
  project_id: 1,
  requirement_id: 1,
  requirement_version_id: 1,
  title: "前端工作台链路评审",
});

const selectedParticipantIds = ref<string[]>(["1", "2"]);

const columns = [
  { key: "review_task_id", label: "评审 ID", sortable: true },
  { key: "title", label: "标题", sortable: true },
  { key: "status", label: "状态", sortable: true },
  { key: "requirement_id", label: "需求 ID", sortable: true },
  { key: "conclusion", label: "结论", sortable: true },
];

const commentColumns = [
  { key: "anchor", label: "锚点", sortable: true },
  { key: "comment_type", label: "类型", sortable: true },
  { key: "content", label: "内容" },
];

const issueColumns = [
  { key: "title", label: "标题", sortable: true },
  { key: "issue_type", label: "问题类型", sortable: true },
  { key: "severity", label: "严重级", sortable: true },
  { key: "status", label: "状态", sortable: true },
];

const tableRows = computed(() =>
  workspace.reviews.map((item) => ({
    review_task_id: item.review_task_id,
    title: item.title,
    status: item.status,
    requirement_id: item.requirement_id,
    conclusion: item.conclusion ?? "-",
  })),
);

const detailEntries = computed(() => {
  if (!selectedReview.value) {
    return [];
  }

  return [
    { label: "需求版本 ID", value: selectedReview.value.requirement_version_id },
    {
      label: "参与人",
      value:
        selectedReview.value.participant_user_ids
          .map((id) => participantNameById.value.get(id) ?? `#${id}`)
          .join(", ") || "-",
    },
    { label: "评论数", value: selectedReview.value.comment_count },
    { label: "问题数", value: selectedReview.value.issue_count },
    { label: "摘要", value: selectedReview.value.summary ?? "-" },
  ];
});

const commentRows = computed(() =>
  (selectedReview.value?.comments ?? []).map((item) => ({
    review_comment_id: item.review_comment_id,
    anchor: `${item.anchor_type}${item.anchor_ref ? ` / ${item.anchor_ref}` : ""}`,
    comment_type: item.comment_type,
    content: item.content,
  })),
);

const issueRows = computed(() =>
  (selectedReview.value?.issues ?? []).map((item) => ({
    review_issue_id: item.review_issue_id,
    title: item.title,
    issue_type: item.issue_type,
    severity: item.severity ?? "-",
    status: item.status,
  })),
);

watch(
  () => form.project_id,
  async () => {
    if (formRequirementOptions.value[0]) {
      form.requirement_id = formRequirementOptions.value[0].value;
      await loadRequirementVersions(form.requirement_id);
      syncReviewDraftTitle();
    }
  },
);

watch(
  () => form.requirement_id,
  async () => {
    await loadRequirementVersions(form.requirement_id);
    syncReviewDraftTitle();
  },
);

onMounted(async () => {
  await workspace.loadUsers();
  if (!workspace.projects.length || !workspace.requirements.length) {
    await workspace.bootstrap();
  }
  if (workspace.users.length) {
    selectedParticipantIds.value = workspace.users.slice(0, 2).map((item) => String(item.user_id));
  }
  if (workspace.projects[0]) {
    filterForm.project_id = workspace.projects[0].project_id;
    form.project_id = workspace.projects[0].project_id;
  }
  if (formRequirementOptions.value[0]) {
    form.requirement_id = formRequirementOptions.value[0].value;
    filterForm.requirement_id = formRequirementOptions.value[0].value;
  }
  await loadRequirementVersions(form.requirement_id);
  syncReviewDraftTitle();
  await syncFromRoute();
});

watch(
  () => [route.query.requirementId, route.query.reviewTaskId].join(":"),
  () => {
    void syncFromRoute();
  },
);

async function loadRequirementVersions(requirementId: number) {
  if (!Number.isFinite(requirementId) || requirementId <= 0) {
    requirementVersions.value = [];
    return;
  }
  requirementVersions.value = await backendApi.getRequirementVersions(requirementId);
  if (requirementVersions.value[0]) {
    form.requirement_version_id = requirementVersions.value[0].requirement_version_id;
  }
}

function syncReviewDraftTitle() {
  const requirement = workspace.requirements.find((item) => item.requirement_id === form.requirement_id);
  if (requirement) {
    form.title = `需求评审：${requirement.requirement_code}`;
  }
}

async function syncFromRoute() {
  const routeRequirementId = route.query.requirementId ? Number(route.query.requirementId) : null;
  const routeReviewTaskId = route.query.reviewTaskId ? Number(route.query.reviewTaskId) : null;

  if (routeRequirementId) {
    filterForm.requirement_id = routeRequirementId;
    form.requirement_id = routeRequirementId;
    await loadRequirementVersions(routeRequirementId);
    syncReviewDraftTitle();
  }

  await applyFilters();

  const targetReviewId = routeReviewTaskId ?? workspace.reviews[0]?.review_task_id ?? null;
  if (targetReviewId) {
    await selectReview(targetReviewId);
  }
}

async function applyFilters() {
  const validation = firstInvalid(
    positiveNumber(filterForm.project_id, "项目 ID"),
    positiveNumber(filterForm.requirement_id, "需求 ID"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善评审筛选条件", "error");
    return;
  }

  const result = await backendApi.getReviews({
    project_id: filterForm.project_id || undefined,
    requirement_id: filterForm.requirement_id || undefined,
  });
  workspace.reviews = result.items;
}

async function submit() {
  const participant_user_ids = selectedParticipantIds.value
    .map((item) => Number(item))
    .filter((item) => Number.isFinite(item) && item > 0);

  const validation = firstInvalid(
    positiveNumber(form.project_id, "项目 ID"),
    positiveNumber(form.requirement_id, "需求 ID"),
    positiveNumber(form.requirement_version_id, "需求版本 ID"),
    requiredText(form.title, "评审标题"),
    nonEmptyNumberList(participant_user_ids, "参与人 ID"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善评审表单", "error");
    return;
  }

  const result = await workspace.createReview({ ...form, participant_user_ids });
  const createdId = extractEntityId(result, "review_task_id");
  if (createdId) {
    await applyFilters();
    await selectReview(createdId);
  }
}

async function selectReview(reviewTaskId: number) {
  selectedReviewId.value = reviewTaskId;
  selectedReview.value = await backendApi.getReviewDrilldown(reviewTaskId);
}

async function openRelatedAssets() {
  if (!selectedReview.value) {
    return;
  }

  await router.push({
    name: "assets",
    query: {
      requirementId: String(selectedReview.value.requirement_id),
      reviewTaskId: String(selectedReview.value.review_task_id),
    },
  });
}

async function openRequirementFromComment(reviewCommentId: number) {
  if (!selectedReview.value) {
    return;
  }

  await router.push({
    name: "requirements",
    query: {
      requirementId: String(selectedReview.value.requirement_id),
      reviewTaskId: String(selectedReview.value.review_task_id),
      reviewCommentId: String(reviewCommentId),
    },
  });
}

async function openAssetsFromIssue(reviewIssueId: number) {
  if (!selectedReview.value) {
    return;
  }

  await router.push({
    name: "assets",
    query: {
      requirementId: String(selectedReview.value.requirement_id),
      reviewTaskId: String(selectedReview.value.review_task_id),
      reviewIssueId: String(reviewIssueId),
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
