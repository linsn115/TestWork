import axios from "axios";

export interface Envelope<T> {
  success: boolean;
  message: string;
  data: T;
}

export interface PagePayload<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface ProjectItem {
  project_id: number;
  project_code: string;
  project_name: string;
  status: string;
  owner_id: number | null;
  description?: string | null;
  requirement_count?: number;
  review_task_count?: number;
  test_point_count?: number;
}

export interface UserItem {
  user_id: number;
  username: string;
  display_name: string;
  email?: string | null;
  status: string;
}

export interface ReleaseItem {
  release_id: number;
  project_id: number;
  release_code: string;
  release_name: string;
  status: string;
}

export interface EnvironmentItem {
  environment_id: number;
  project_id: number;
  env_code: string;
  env_name: string;
  env_type: string;
  status: string;
}

export interface ModuleItem {
  module_id: number;
  project_id: number;
  module_code: string;
  module_name: string;
  parent_id?: number | null;
  status: string;
}

export interface RequirementItem {
  requirement_id: number;
  requirement_code: string;
  title: string;
  status: string;
  current_version_no: number;
  release_id?: number | null;
}

export interface RequirementVersionSummaryItem {
  requirement_version_id: number;
  requirement_id: number;
  version_no: number;
  review_status: string;
  is_baseline: boolean;
}

export interface RequirementDetail extends RequirementItem {
  project_id: number;
  module_id?: number | null;
  owner_id?: number | null;
  current_version_id: number;
  current_version: {
    requirement_version_id: number;
    title: string;
    content: string;
    acceptance_criteria?: string | null;
    priority?: string | null;
    review_status: string;
  };
  relations: {
    test_points: number;
    test_cases: number;
    execution_plans: number;
    bugs: number;
    reports: number;
  };
}

export interface RequirementDrilldown extends RequirementDetail {
  reviews: Array<{
    review_task_id: number;
    title: string;
    status: string;
    conclusion?: string | null;
  }>;
  test_points: Array<{
    test_point_id: number;
    title: string;
    status: string;
    coverage_type: string;
  }>;
  test_cases: Array<{
    test_case_id: number;
    title: string;
    status: string;
    framework_type: string;
  }>;
}

export interface ReviewItem {
  review_task_id: number;
  requirement_id: number;
  title: string;
  status: string;
  conclusion?: string | null;
}

export interface ReviewDetail extends ReviewItem {
  project_id: number;
  requirement_version_id: number;
  owner_id?: number | null;
  participant_user_ids: number[];
  summary?: string | null;
  comment_count: number;
  issue_count: number;
}

export interface ReviewDrilldown extends ReviewDetail {
  comments: Array<{
    review_comment_id: number;
    anchor_type: string;
    anchor_ref?: string | null;
    content: string;
    comment_type: string;
  }>;
  issues: Array<{
    review_issue_id: number;
    issue_type: string;
    severity?: string | null;
    title: string;
    status: string;
    resolution?: string | null;
  }>;
}

export interface TestPointItem {
  test_point_id: number;
  requirement_id: number;
  title: string;
  coverage_type: string;
  status: string;
}

export interface TestCaseItem {
  test_case_id: number;
  requirement_id: number;
  title: string;
  framework_type: string;
  status: string;
}

export interface ExecutionPlanItem {
  execution_plan_id: number;
  plan_name: string;
  status: string;
  trigger_type: string;
  environment_id: number;
}

export interface ExecutionPlanDetail extends ExecutionPlanItem {
  project_id: number;
  release_id?: number | null;
  plan_no: string;
  scope_type: string;
  scope_ref?: string | null;
  framework_types: string[];
  linked_case_version_ids: number[];
}

export interface ExecutionJobItem {
  execution_job_id: number;
  execution_plan_id: number;
  status: string;
  framework_type: string;
  trigger_source: string;
}

export interface ExecutionJobDetail extends ExecutionJobItem {
  project_id: number;
  release_id?: number | null;
  job_no: string;
  retry_count: number;
  summary_json?: string | null;
}

export interface BugItem {
  bug_id: number;
  bug_no: string;
  title: string;
  severity: string;
  status: string;
  external_system?: string | null;
}

export interface BugDetail extends BugItem {
  project_id: number;
  requirement_id: number;
  test_case_id?: number | null;
  description?: string | null;
  priority?: string | null;
  sync_status: string;
}

export interface ReportItem {
  report_id: number;
  report_no: string;
  report_type: string;
  publish_status: string;
  conclusion_level?: string | null;
}

export interface ReportDetail extends ReportItem {
  project_id: number;
  release_id?: number | null;
  scope_ref?: string | null;
  version_no: number;
  risk_summary?: string | null;
  ai_summary?: string | null;
}

export interface TestPointVersionItem {
  test_point_version_id: number;
  test_point_id: number;
  title: string;
  status: string;
  coverage_type: string;
}

export interface TestCaseVersionItem {
  test_case_version_id: number;
  test_case_id: number;
  title: string;
  status: string;
  framework_type: string;
}

export interface ProjectCreatePayload {
  project_code: string;
  project_name: string;
  owner_id: number;
  status?: string;
  description?: string;
}

export interface ProjectUpdatePayload {
  project_name?: string;
  owner_id?: number;
  status?: string;
  description?: string;
}

export interface UserCreatePayload {
  username: string;
  display_name: string;
  email?: string;
}

export interface ReleaseCreatePayload {
  release_code: string;
  release_name: string;
  status?: string;
  description?: string;
}

export interface ReleaseUpdatePayload {
  release_name?: string;
  status?: string;
  description?: string;
}

export interface ModuleCreatePayload {
  module_code: string;
  module_name: string;
  parent_id?: number;
  path?: string;
  sort_no?: number;
  status?: string;
}

export interface ModuleUpdatePayload {
  module_name?: string;
  parent_id?: number;
  path?: string;
  sort_no?: number;
  status?: string;
}

export interface EnvironmentCreatePayload {
  env_code: string;
  env_name: string;
  env_type: string;
  base_url?: string;
  status?: string;
}

export interface EnvironmentUpdatePayload {
  env_name?: string;
  env_type?: string;
  base_url?: string;
  status?: string;
}

export interface RequirementCreatePayload {
  project_id: number;
  release_id?: number;
  module_id?: number;
  requirement_code: string;
  title: string;
  content: string;
  acceptance_criteria?: string;
  priority?: string;
  owner_id: number;
}

export interface ReviewTaskCreatePayload {
  project_id: number;
  requirement_id: number;
  requirement_version_id: number;
  title: string;
  participant_user_ids: number[];
}

export interface TestPointGeneratePayload {
  project_id: number;
  requirement_id: number;
  requirement_version_id: number;
  template_version?: string;
}

export interface TestCaseGeneratePayload {
  project_id: number;
  requirement_id: number;
  test_point_id: number;
  test_point_version_id: number;
  framework_type: string;
}

export interface ExecutionPlanCreatePayload {
  project_id: number;
  release_id?: number;
  plan_name: string;
  scope_type: string;
  scope_ref?: string;
  environment_id: number;
  trigger_type: string;
  framework_types: string[];
  test_case_version_ids: number[];
}

export interface BugAutoCreatePayload {
  project_id: number;
  requirement_id: number;
  test_case_id?: number;
  title: string;
  description?: string;
  severity: string;
  external_system?: string;
}

export interface ReportGeneratePayload {
  project_id: number;
  release_id?: number;
  report_type: string;
  scope_ref?: string;
  conclusion_level?: string;
}

export interface DeliveryFilter {
  project_id?: number;
  requirement_id?: number;
  release_id?: number;
  status?: string;
  publish_status?: string;
  execution_plan_id?: number;
}

export interface RequirementFilter {
  project_id?: number;
  status?: string;
}

export interface ReviewFilter {
  project_id?: number;
  requirement_id?: number;
}

export interface AssetFilter {
  project_id?: number;
  requirement_id?: number;
}

const fallbackApiHost =
  typeof window !== "undefined" && window.location.hostname === "127.0.0.1"
    ? "127.0.0.1"
    : "localhost";
const baseURL = import.meta.env.VITE_API_BASE_URL ?? `http://${fallbackApiHost}:8000/api/v1`;

export const api = axios.create({
  baseURL,
  timeout: 15000,
});

async function getPage<T>(
  path: string,
  params?: Record<string, string | number | undefined>,
): Promise<PagePayload<T>> {
  const response = await api.get<Envelope<PagePayload<T>>>(path, { params });
  return response.data.data;
}

async function postData<T, P>(path: string, payload: P): Promise<T> {
  const response = await api.post<Envelope<T>>(path, payload);
  return response.data.data;
}

async function getData<T>(path: string): Promise<T> {
  const response = await api.get<Envelope<T>>(path);
  return response.data.data;
}

export const backendApi = {
  getUsers: () => getPage<UserItem>("/users"),
  createUser: (payload: UserCreatePayload) => postData<UserItem, UserCreatePayload>("/users", payload),

  getProjects: () => getPage<ProjectItem>("/projects"),
  createProject: (payload: ProjectCreatePayload) => postData<ProjectItem, ProjectCreatePayload>("/projects", payload),
  updateProject: (projectId: number, payload: ProjectUpdatePayload) =>
    api.put<Envelope<ProjectItem>>(`/projects/${projectId}`, payload),
  getProjectReleases: (projectId: number) => getData<ReleaseItem[]>(`/projects/${projectId}/releases`),
  getProjectEnvironments: (projectId: number) => getData<EnvironmentItem[]>(`/projects/${projectId}/environments`),
  getProjectModules: (projectId: number) => getData<ModuleItem[]>(`/projects/${projectId}/modules`),
  createProjectRelease: (projectId: number, payload: ReleaseCreatePayload) =>
    postData<ReleaseItem, ReleaseCreatePayload>(`/projects/${projectId}/releases`, payload),
  createProjectModule: (projectId: number, payload: ModuleCreatePayload) =>
    postData<ModuleItem, ModuleCreatePayload>(`/projects/${projectId}/modules`, payload),
  createProjectEnvironment: (projectId: number, payload: EnvironmentCreatePayload) =>
    postData<EnvironmentItem, EnvironmentCreatePayload>(`/projects/${projectId}/environments`, payload),
  deleteProjectRelease: (projectId: number, releaseId: number) =>
    api.delete<Envelope<null>>(`/projects/${projectId}/releases/${releaseId}`),
  deleteProjectModule: (projectId: number, moduleId: number) =>
    api.delete<Envelope<null>>(`/projects/${projectId}/modules/${moduleId}`),
  deleteProjectEnvironment: (projectId: number, environmentId: number) =>
    api.delete<Envelope<null>>(`/projects/${projectId}/environments/${environmentId}`),
  updateProjectRelease: (projectId: number, releaseId: number, payload: ReleaseUpdatePayload) =>
    api.patch<Envelope<ReleaseItem>>(`/projects/${projectId}/releases/${releaseId}`, payload),
  updateProjectModule: (projectId: number, moduleId: number, payload: ModuleUpdatePayload) =>
    api.patch<Envelope<ModuleItem>>(`/projects/${projectId}/modules/${moduleId}`, payload),
  updateProjectEnvironment: (projectId: number, environmentId: number, payload: EnvironmentUpdatePayload) =>
    api.patch<Envelope<EnvironmentItem>>(`/projects/${projectId}/environments/${environmentId}`, payload),

  getRequirements: (params?: RequirementFilter) =>
    getPage<RequirementItem>("/requirements", params as Record<string, string | number | undefined> | undefined),
  getRequirement: (requirementId: number) => getData<RequirementDetail>(`/requirements/${requirementId}`),
  getRequirementDrilldown: (requirementId: number) =>
    getData<RequirementDrilldown>(`/requirements/${requirementId}/drilldown`),
  getRequirementVersions: (requirementId: number) =>
    getData<RequirementVersionSummaryItem[]>(`/requirements/${requirementId}/versions`),
  createRequirement: (payload: RequirementCreatePayload) =>
    postData<Record<string, unknown>, RequirementCreatePayload>("/requirements", payload),

  getReviews: (params?: ReviewFilter) =>
    getPage<ReviewItem>("/review-tasks", params as Record<string, string | number | undefined> | undefined),
  getReview: (reviewTaskId: number) => getData<ReviewDetail>(`/review-tasks/${reviewTaskId}`),
  getReviewDrilldown: (reviewTaskId: number) =>
    getData<ReviewDrilldown>(`/review-tasks/${reviewTaskId}/drilldown`),
  createReview: (payload: ReviewTaskCreatePayload) =>
    postData<Record<string, unknown>, ReviewTaskCreatePayload>("/review-tasks", payload),

  getTestPoints: (params?: AssetFilter) =>
    getPage<TestPointItem>("/test-points", params as Record<string, string | number | undefined> | undefined),
  generateTestPoints: (payload: TestPointGeneratePayload) =>
    postData<{ items: TestPointVersionItem[] }, TestPointGeneratePayload>("/test-points/generate", payload),
  getTestPointVersions: (testPointId: number) =>
    getData<TestPointVersionItem[]>(`/test-points/${testPointId}/versions`),

  getTestCases: (params?: AssetFilter) =>
    getPage<TestCaseItem>("/test-cases", params as Record<string, string | number | undefined> | undefined),
  generateTestCases: (payload: TestCaseGeneratePayload) =>
    postData<{ items: TestCaseVersionItem[] }, TestCaseGeneratePayload>("/test-cases/generate", payload),
  getTestCaseVersions: (testCaseId: number) =>
    getData<TestCaseVersionItem[]>(`/test-cases/${testCaseId}/versions`),

  getExecutionPlans: (params?: DeliveryFilter) =>
    getPage<ExecutionPlanItem>("/executions/plans", params as Record<string, string | number | undefined> | undefined),
  getExecutionPlan: (executionPlanId: number) =>
    getData<ExecutionPlanDetail>(`/executions/plans/${executionPlanId}`),
  createExecutionPlan: (payload: ExecutionPlanCreatePayload) =>
    postData<ExecutionPlanItem, ExecutionPlanCreatePayload>("/executions/plans", payload),

  getExecutionJobs: (params?: DeliveryFilter) =>
    getPage<ExecutionJobItem>("/executions/jobs", params as Record<string, string | number | undefined> | undefined),
  getExecutionJob: (executionJobId: number) =>
    getData<ExecutionJobDetail>(`/executions/jobs/${executionJobId}`),

  getBugs: (params?: DeliveryFilter) =>
    getPage<BugItem>("/bugs", params as Record<string, string | number | undefined> | undefined),
  getBug: (bugId: number) => getData<BugDetail>(`/bugs/${bugId}`),
  autoCreateBug: (payload: BugAutoCreatePayload) =>
    postData<Record<string, unknown>, BugAutoCreatePayload>("/bugs/auto-create", payload),

  getReports: (params?: DeliveryFilter) =>
    getPage<ReportItem>("/reports", params as Record<string, string | number | undefined> | undefined),
  getReport: (reportId: number) => getData<ReportDetail>(`/reports/${reportId}`),
  generateReport: (payload: ReportGeneratePayload) =>
    postData<Record<string, unknown>, ReportGeneratePayload>("/reports/generate", payload),
};
