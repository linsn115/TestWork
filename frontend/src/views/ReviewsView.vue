<template>
  <div class="panel-grid">
    <div class="wide-panel stack">
      <ActionPanel title="评审筛选" copy="按项目和需求筛选评审任务。">
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目 ID</span>
            <input v-model.number="filterForm.project_id" class="control" type="number" min="1" />
          </label>
          <label class="field">
            <span class="field-label">需求 ID</span>
            <input v-model.number="filterForm.requirement_id" class="control" type="number" min="1" />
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
            <span class="field-label">项目 ID</span>
            <input v-model.number="form.project_id" class="control" type="number" min="1" />
          </label>
          <label class="field">
            <span class="field-label">需求 ID</span>
            <input v-model.number="form.requirement_id" class="control" type="number" min="1" />
          </label>
          <label class="field">
            <span class="field-label">需求版本 ID</span>
            <input v-model.number="form.requirement_version_id" class="control" type="number" min="1" />
          </label>
          <label class="field">
            <span class="field-label">评审标题</span>
            <input v-model="form.title" class="control" />
          </label>
          <label class="field">
            <span class="field-label">参与人 ID</span>
            <input v-model="participantInput" class="control" placeholder="1,2,3" />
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
import { backendApi, type ReviewDrilldown } from "@/lib/api";
import { firstInvalid, nonEmptyNumberList, positiveNumber, requiredText } from "@/lib/validation";
import { useWorkspaceStore } from "@/stores/workspace";

const workspace = useWorkspaceStore();
const route = useRoute();
const router = useRouter();

const selectedReviewId = ref<number | null>(null);
const selectedReview = ref<ReviewDrilldown | null>(null);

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

const participantInput = ref("1,2");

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
    { label: "参与人", value: selectedReview.value.participant_user_ids.join(", ") || "-" },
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

onMounted(async () => {
  await syncFromRoute();
});

watch(
  () => [route.query.requirementId, route.query.reviewTaskId].join(":"),
  () => {
    void syncFromRoute();
  },
);

async function syncFromRoute() {
  const routeRequirementId = route.query.requirementId ? Number(route.query.requirementId) : null;
  const routeReviewTaskId = route.query.reviewTaskId ? Number(route.query.reviewTaskId) : null;

  if (routeRequirementId) {
    filterForm.requirement_id = routeRequirementId;
    form.requirement_id = routeRequirementId;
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
  const participant_user_ids = participantInput.value
    .split(",")
    .map((item) => Number(item.trim()))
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
