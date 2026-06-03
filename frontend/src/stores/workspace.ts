import { defineStore } from "pinia";

import {
  backendApi,
  type BugAutoCreatePayload,
  type BugItem,
  type ExecutionJobItem,
  type ExecutionPlanCreatePayload,
  type ExecutionPlanItem,
  type ProjectCreatePayload,
  type ProjectItem,
  type ReportGeneratePayload,
  type ReportItem,
  type RequirementCreatePayload,
  type RequirementItem,
  type ReviewItem,
  type ReviewTaskCreatePayload,
  type TestCaseGeneratePayload,
  type TestCaseItem,
  type TestCaseVersionItem,
  type TestPointGeneratePayload,
  type TestPointItem,
  type TestPointVersionItem,
} from "@/lib/api";

interface WorkspaceState {
  loading: boolean;
  actionLoading: boolean;
  projects: ProjectItem[];
  requirements: RequirementItem[];
  reviews: ReviewItem[];
  testPoints: TestPointItem[];
  testCases: TestCaseItem[];
  executionPlans: ExecutionPlanItem[];
  executionJobs: ExecutionJobItem[];
  bugs: BugItem[];
  reports: ReportItem[];
  latestGeneratedTestPointVersions: TestPointVersionItem[];
  latestGeneratedTestCaseVersions: TestCaseVersionItem[];
  error: string | null;
  actionMessage: string | null;
  actionTone: "success" | "error" | null;
}

export const useWorkspaceStore = defineStore("workspace", {
  state: (): WorkspaceState => ({
    loading: false,
    actionLoading: false,
    projects: [],
    requirements: [],
    reviews: [],
    testPoints: [],
    testCases: [],
    executionPlans: [],
    executionJobs: [],
    bugs: [],
    reports: [],
    latestGeneratedTestPointVersions: [],
    latestGeneratedTestCaseVersions: [],
    error: null,
    actionMessage: null,
    actionTone: null,
  }),
  getters: {
    totalAssets(state): number {
      return state.testPoints.length + state.testCases.length;
    },
  },
  actions: {
    async bootstrap(): Promise<void> {
      this.loading = true;
      this.error = null;
      try {
        const [
          projects,
          requirements,
          reviews,
          testPoints,
          testCases,
          executionPlans,
          executionJobs,
          bugs,
          reports,
        ] = await Promise.all([
          backendApi.getProjects(),
          backendApi.getRequirements(),
          backendApi.getReviews(),
          backendApi.getTestPoints(),
          backendApi.getTestCases(),
          backendApi.getExecutionPlans(),
          backendApi.getExecutionJobs(),
          backendApi.getBugs(),
          backendApi.getReports(),
        ]);

        this.projects = projects.items;
        this.requirements = requirements.items;
        this.reviews = reviews.items;
        this.testPoints = testPoints.items;
        this.testCases = testCases.items;
        this.executionPlans = executionPlans.items;
        this.executionJobs = executionJobs.items;
        this.bugs = bugs.items;
        this.reports = reports.items;
      } catch (error) {
        this.error = error instanceof Error ? error.message : "加载失败";
      } finally {
        this.loading = false;
      }
    },

    clearActionFeedback(): void {
      this.actionMessage = null;
      this.actionTone = null;
    },

    setActionFeedback(message: string, tone: "success" | "error"): void {
      this.actionMessage = message;
      this.actionTone = tone;
    },

    async performAction<T>(runner: () => Promise<T>, successMessage = "操作完成"): Promise<T | null> {
      this.actionLoading = true;
      this.error = null;
      this.clearActionFeedback();
      try {
        const result = await runner();
        await this.bootstrap();
        this.setActionFeedback(successMessage, "success");
        return result;
      } catch (error) {
        const message = error instanceof Error ? error.message : "操作失败";
        this.error = message;
        this.setActionFeedback(message, "error");
        return null;
      } finally {
        this.actionLoading = false;
      }
    },

    createProject(payload: ProjectCreatePayload) {
      return this.performAction(() => backendApi.createProject(payload), "项目创建成功");
    },

    createRequirement(payload: RequirementCreatePayload) {
      return this.performAction(() => backendApi.createRequirement(payload), "需求创建成功");
    },

    createReview(payload: ReviewTaskCreatePayload) {
      return this.performAction(() => backendApi.createReview(payload), "评审任务创建成功");
    },

    async generateTestPoints(payload: TestPointGeneratePayload) {
      const result: { items: TestPointVersionItem[] } | null = await this.performAction(() =>
        backendApi.generateTestPoints(payload),
        "测试点生成成功",
      );
      if (result) {
        this.latestGeneratedTestPointVersions = result.items;
      }
      return result;
    },

    async generateTestCases(payload: TestCaseGeneratePayload) {
      const result: { items: TestCaseVersionItem[] } | null = await this.performAction(() =>
        backendApi.generateTestCases(payload),
        "测试用例生成成功",
      );
      if (result) {
        this.latestGeneratedTestCaseVersions = result.items;
      }
      return result;
    },

    createExecutionPlan(payload: ExecutionPlanCreatePayload) {
      return this.performAction(() => backendApi.createExecutionPlan(payload), "执行计划创建成功");
    },

    createBug(payload: BugAutoCreatePayload) {
      return this.performAction(() => backendApi.autoCreateBug(payload), "Bug 创建成功");
    },

    createReport(payload: ReportGeneratePayload) {
      return this.performAction(() => backendApi.generateReport(payload), "报告生成成功");
    },
  },
});
