import { defineStore } from "pinia";
import axios from "axios";

import {
  backendApi,
  type BugAutoCreatePayload,
  type BugItem,
  type ExecutionJobItem,
  type ExecutionPlanCreatePayload,
  type ExecutionPlanItem,
  type EnvironmentCreatePayload,
  type EnvironmentUpdatePayload,
  type ModuleCreatePayload,
  type ModuleUpdatePayload,
  type ProjectCreatePayload,
  type ProjectItem,
  type ProjectUpdatePayload,
  type ReleaseCreatePayload,
  type ReleaseUpdatePayload,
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
  type UserCreatePayload,
  type UserItem,
} from "@/lib/api";

interface WorkspaceState {
  loading: boolean;
  actionLoading: boolean;
  users: UserItem[];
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
    users: [],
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
    resolveErrorMessage(error: unknown, fallback: string): string {
      if (axios.isAxiosError(error)) {
        const responseMessage = error.response?.data?.message;
        if (typeof responseMessage === "string" && responseMessage.trim()) {
          return responseMessage;
        }
      }
      return error instanceof Error ? error.message : fallback;
    },

    async loadUsers(force = false): Promise<void> {
      if (!force && this.users.length) {
        return;
      }
      const users = await backendApi.getUsers();
      this.users = users.items;
    },

    async bootstrap(): Promise<void> {
      this.loading = true;
      this.error = null;
      try {
        await this.loadUsers(true);
        const projects = await backendApi.getProjects();
        const requirements = await backendApi.getRequirements();
        const reviews = await backendApi.getReviews();
        const testPoints = await backendApi.getTestPoints();
        const testCases = await backendApi.getTestCases();
        const executionPlans = await backendApi.getExecutionPlans();
        const executionJobs = await backendApi.getExecutionJobs();
        const bugs = await backendApi.getBugs();
        const reports = await backendApi.getReports();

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
        this.error = this.resolveErrorMessage(error, "加载失败");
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
        const message = this.resolveErrorMessage(error, "操作失败");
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

    updateProject(projectId: number, payload: ProjectUpdatePayload) {
      return this.performAction(
        () => backendApi.updateProject(projectId, payload).then((response) => response.data.data),
        "项目已更新",
      );
    },

    createUser(payload: UserCreatePayload) {
      return this.performAction(() => backendApi.createUser(payload), "负责人已添加");
    },

    createProjectRelease(projectId: number, payload: ReleaseCreatePayload) {
      return this.performAction(() => backendApi.createProjectRelease(projectId, payload), "发版已添加");
    },

    createProjectModule(projectId: number, payload: ModuleCreatePayload) {
      return this.performAction(() => backendApi.createProjectModule(projectId, payload), "模块已添加");
    },

    createProjectEnvironment(projectId: number, payload: EnvironmentCreatePayload) {
      return this.performAction(() => backendApi.createProjectEnvironment(projectId, payload), "环境已添加");
    },

    deleteProjectRelease(projectId: number, releaseId: number) {
      return this.performAction(
        () => backendApi.deleteProjectRelease(projectId, releaseId).then(() => null),
        "发版已删除",
      );
    },

    deleteProjectModule(projectId: number, moduleId: number) {
      return this.performAction(
        () => backendApi.deleteProjectModule(projectId, moduleId).then(() => null),
        "模块已删除",
      );
    },

    deleteProjectEnvironment(projectId: number, environmentId: number) {
      return this.performAction(
        () => backendApi.deleteProjectEnvironment(projectId, environmentId).then(() => null),
        "环境已删除",
      );
    },

    updateProjectRelease(projectId: number, releaseId: number, payload: ReleaseUpdatePayload) {
      return this.performAction(
        () => backendApi.updateProjectRelease(projectId, releaseId, payload).then((response) => response.data.data),
        "发版已更新",
      );
    },

    updateProjectModule(projectId: number, moduleId: number, payload: ModuleUpdatePayload) {
      return this.performAction(
        () => backendApi.updateProjectModule(projectId, moduleId, payload).then((response) => response.data.data),
        "模块已更新",
      );
    },

    updateProjectEnvironment(projectId: number, environmentId: number, payload: EnvironmentUpdatePayload) {
      return this.performAction(
        () =>
          backendApi
            .updateProjectEnvironment(projectId, environmentId, payload)
            .then((response) => response.data.data),
        "环境已更新",
      );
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
