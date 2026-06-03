<template>
  <div class="panel-grid">
    <div class="wide-panel stack">
      <DataTablePanel
        title="项目工作台"
        copy="按表格方式查看项目状态、负责人和需求覆盖范围。"
        :rows="tableRows"
        :columns="columns"
        :loading="workspace.loading"
        row-key="project_id"
        :selected-value="selectedProjectId"
        @select="selectProject"
      />
    </div>

    <div class="side-panel stack">
      <DetailPanel
        title="项目详情"
        copy="查看当前选中项目的基础信息和覆盖情况。"
        :entries="detailEntries"
      />

      <ActionPanel
        title="编辑当前项目"
        copy="修改当前选中项目的名称、负责人、状态和描述。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目名称</span>
            <input v-model="projectEditForm.project_name" class="control" placeholder="Web Regression" />
          </label>
          <label class="field">
            <span class="field-label">负责人</span>
            <select v-model.number="projectEditForm.owner_id" class="control-select">
              <option v-for="owner in ownerOptions" :key="owner.user_id" :value="owner.user_id">
                {{ owner.display_name }} (#{{ owner.user_id }})
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">状态</span>
            <select v-model="projectEditForm.status" class="control-select">
              <option value="PLANNING">规划中</option>
              <option value="IN_PROGRESS">进行中</option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">描述</span>
            <textarea v-model="projectEditForm.description" class="control-textarea"></textarea>
          </label>
          <div class="action-row">
            <button
              class="button-primary"
              type="button"
              :disabled="workspace.actionLoading || !selectedProjectId"
              @click="updateProject"
            >
              保存当前项目
            </button>
          </div>
        </div>
      </ActionPanel>

      <DetailPanel
        title="发版概览"
        copy="查看当前项目下的发版资源。"
        :entries="releaseEntries"
      />
      <DataTablePanel
        title="发版列表"
        copy="点击发版后可执行编辑或删除。"
        :rows="releaseRows"
        :columns="releaseColumns"
        row-key="release_id"
        :selected-value="selectedReleaseId"
        :page-size="4"
        empty-text="当前项目暂无发版。"
        @select="(row) => void selectRelease(Number(row.release_id))"
      />
      <ActionPanel
        title="管理发版"
        copy="为当前项目新增发版，或修改当前选中发版。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">发版编码</span>
            <input v-model="releaseForm.release_code" class="control" placeholder="1.1.0" />
          </label>
          <label class="field">
            <span class="field-label">发版名称</span>
            <input v-model="releaseForm.release_name" class="control" placeholder="Release 1.1" />
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="createRelease">
              添加发版
            </button>
            <button
              class="button-secondary"
              type="button"
              :disabled="workspace.actionLoading || !selectedReleaseId"
              @click="updateRelease"
            >
              保存当前发版
            </button>
            <button
              class="button-secondary"
              type="button"
              :disabled="workspace.actionLoading || !selectedReleaseId"
              @click="deleteRelease"
            >
              删除当前发版
            </button>
          </div>
        </div>
      </ActionPanel>

      <DetailPanel
        title="模块概览"
        copy="查看当前项目下的模块资源。"
        :entries="moduleEntries"
      />
      <DataTablePanel
        title="模块列表"
        copy="点击模块后可执行编辑或删除。"
        :rows="moduleRows"
        :columns="moduleColumns"
        row-key="module_id"
        :selected-value="selectedModuleId"
        :page-size="4"
        empty-text="当前项目暂无模块。"
        @select="(row) => void selectModule(Number(row.module_id))"
      />
      <ActionPanel
        title="管理模块"
        copy="为当前项目新增模块，或修改当前选中模块。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">模块编码</span>
            <input v-model="moduleForm.module_code" class="control" placeholder="WEB" />
          </label>
          <label class="field">
            <span class="field-label">模块名称</span>
            <input v-model="moduleForm.module_name" class="control" placeholder="Web Module" />
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="createModule">
              添加模块
            </button>
            <button
              class="button-secondary"
              type="button"
              :disabled="workspace.actionLoading || !selectedModuleId"
              @click="updateModule"
            >
              保存当前模块
            </button>
            <button
              class="button-secondary"
              type="button"
              :disabled="workspace.actionLoading || !selectedModuleId"
              @click="deleteModule"
            >
              删除当前模块
            </button>
          </div>
        </div>
      </ActionPanel>

      <DetailPanel
        title="环境概览"
        copy="查看当前项目下的环境资源。"
        :entries="environmentEntries"
      />
      <DataTablePanel
        title="环境列表"
        copy="点击环境后可执行编辑或删除。"
        :rows="environmentRows"
        :columns="environmentColumns"
        row-key="environment_id"
        :selected-value="selectedEnvironmentId"
        :page-size="4"
        empty-text="当前项目暂无环境。"
        @select="(row) => void selectEnvironment(Number(row.environment_id))"
      />
      <ActionPanel
        title="管理环境"
        copy="为当前项目新增环境，或修改当前选中环境。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">环境编码</span>
            <input v-model="environmentForm.env_code" class="control" placeholder="UAT" />
          </label>
          <label class="field">
            <span class="field-label">环境名称</span>
            <input v-model="environmentForm.env_name" class="control" placeholder="UAT Environment" />
          </label>
          <label class="field">
            <span class="field-label">环境类型</span>
            <input v-model="environmentForm.env_type" class="control" placeholder="TEST" />
          </label>
          <label class="field">
            <span class="field-label">基础地址</span>
            <input v-model="environmentForm.base_url" class="control" placeholder="https://uat.example.com" />
          </label>
          <div class="action-row">
            <button
              class="button-primary"
              type="button"
              :disabled="workspace.actionLoading"
              @click="createEnvironment"
            >
              添加环境
            </button>
            <button
              class="button-secondary"
              type="button"
              :disabled="workspace.actionLoading || !selectedEnvironmentId"
              @click="updateEnvironment"
            >
              保存当前环境
            </button>
            <button
              class="button-secondary"
              type="button"
              :disabled="workspace.actionLoading || !selectedEnvironmentId"
              @click="deleteEnvironment"
            >
              删除当前环境
            </button>
          </div>
        </div>
      </ActionPanel>

      <ActionPanel
        title="创建项目"
        copy="通过当前后端接口直接创建一个新项目。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">项目编码</span>
            <input v-model="form.project_code" class="control" placeholder="ATP-WEB" />
          </label>
          <label class="field">
            <span class="field-label">项目名称</span>
            <input v-model="form.project_name" class="control" placeholder="Web Regression" />
          </label>
          <label class="field">
            <span class="field-label">负责人</span>
            <select v-model.number="form.owner_id" class="control-select">
              <option v-for="owner in ownerOptions" :key="owner.user_id" :value="owner.user_id">
                {{ owner.display_name }} (#{{ owner.user_id }})
              </option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">状态</span>
            <select v-model="form.status" class="control-select">
              <option value="PLANNING">规划中</option>
              <option value="IN_PROGRESS">进行中</option>
            </select>
          </label>
          <label class="field">
            <span class="field-label">描述</span>
            <textarea v-model="form.description" class="control-textarea"></textarea>
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="submit">
              创建项目
            </button>
          </div>
        </div>
      </ActionPanel>

      <ActionPanel
        title="新增负责人"
        copy="添加系统用户后，可直接回填为当前项目负责人。"
        :status-text="workspace.actionLoading ? '提交中' : null"
      >
        <div class="field-grid">
          <label class="field">
            <span class="field-label">用户名</span>
            <input v-model="ownerForm.username" class="control" placeholder="zhangsan" />
          </label>
          <label class="field">
            <span class="field-label">显示名</span>
            <input v-model="ownerForm.display_name" class="control" placeholder="张三" />
          </label>
          <label class="field">
            <span class="field-label">邮箱</span>
            <input v-model="ownerForm.email" class="control" placeholder="zhangsan@example.com" />
          </label>
          <div class="action-row">
            <button class="button-primary" type="button" :disabled="workspace.actionLoading" @click="createOwner">
              添加负责人
            </button>
          </div>
        </div>
      </ActionPanel>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from "vue";

import ActionPanel from "@/components/ActionPanel.vue";
import DataTablePanel from "@/components/DataTablePanel.vue";
import DetailPanel from "@/components/DetailPanel.vue";
import { backendApi, type EnvironmentItem, type ModuleItem, type ReleaseItem } from "@/lib/api";
import { firstInvalid, positiveNumber, requiredText } from "@/lib/validation";
import { useWorkspaceStore } from "@/stores/workspace";

const workspace = useWorkspaceStore();
const selectedProjectId = ref<number | null>(null);
const selectedReleaseId = ref<number | null>(null);
const selectedModuleId = ref<number | null>(null);
const selectedEnvironmentId = ref<number | null>(null);

const releases = ref<ReleaseItem[]>([]);
const modules = ref<ModuleItem[]>([]);
const environments = ref<EnvironmentItem[]>([]);

function createProjectDraft() {
  const existingCodes = new Set(workspace.projects.map((item) => item.project_code.toUpperCase()));
  let projectCode = "ATP-WEB";
  let projectName = "Web Regression";

  if (existingCodes.has(projectCode)) {
    let suffix = 2;
    while (existingCodes.has(`ATP-WEB-${suffix}`)) {
      suffix += 1;
    }
    projectCode = `ATP-WEB-${suffix}`;
    projectName = `Web Regression ${suffix}`;
  }

  return {
    project_code: projectCode,
    project_name: projectName,
    owner_id: workspace.users[0]?.user_id ?? 1,
    status: "PLANNING",
    description: "负责前端与 Web UI 自动化测试的基础平台建设。",
  };
}

const form = reactive(createProjectDraft());
const projectEditForm = reactive({
  project_name: "",
  owner_id: 1,
  status: "PLANNING",
  description: "",
});
const ownerForm = reactive({
  username: "",
  display_name: "",
  email: "",
});
const releaseForm = reactive({
  release_code: "1.1.0",
  release_name: "Release 1.1",
});
const moduleForm = reactive({
  module_code: "WEB",
  module_name: "Web Module",
});
const environmentForm = reactive({
  env_code: "UAT",
  env_name: "UAT Environment",
  env_type: "TEST",
  base_url: "",
});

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

const columns = [
  { key: "project_code", label: "项目编码", sortable: true },
  { key: "project_name", label: "项目名称", sortable: true },
  { key: "status", label: "状态", sortable: true },
  { key: "owner", label: "负责人" },
  { key: "coverage", label: "覆盖概览" },
];

const releaseColumns = [
  { key: "release_code", label: "发版编码", sortable: true },
  { key: "release_name", label: "发版名称", sortable: true },
  { key: "status", label: "状态", sortable: true },
];

const moduleColumns = [
  { key: "module_code", label: "模块编码", sortable: true },
  { key: "module_name", label: "模块名称", sortable: true },
  { key: "status", label: "状态", sortable: true },
];

const environmentColumns = [
  { key: "env_code", label: "环境编码", sortable: true },
  { key: "env_name", label: "环境名称", sortable: true },
  { key: "env_type", label: "环境类型", sortable: true },
  { key: "status", label: "状态", sortable: true },
];

const tableRows = computed(() =>
  workspace.projects.map((item) => ({
    project_id: item.project_id,
    project_code: item.project_code,
    project_name: item.project_name,
    status: item.status,
    owner: item.owner_id ? ownerNameById.value.get(item.owner_id) ?? `#${item.owner_id}` : "-",
    coverage: `需求 ${item.requirement_count ?? 0} / 评审 ${item.review_task_count ?? 0} / 测试点 ${
      item.test_point_count ?? 0
    }`,
  })),
);

const selectedProject = computed(
  () => workspace.projects.find((item) => item.project_id === selectedProjectId.value) ?? null,
);

const detailEntries = computed(() => {
  if (!selectedProject.value) {
    return [];
  }

  return [
    { label: "项目编码", value: selectedProject.value.project_code },
    { label: "项目名称", value: selectedProject.value.project_name },
    { label: "状态", value: selectedProject.value.status },
    {
      label: "负责人",
      value: selectedProject.value.owner_id
        ? ownerNameById.value.get(selectedProject.value.owner_id) ?? `#${selectedProject.value.owner_id}`
        : "-",
    },
    {
      label: "覆盖概览",
      value: `需求 ${selectedProject.value.requirement_count ?? 0} / 评审 ${
        selectedProject.value.review_task_count ?? 0
      } / 测试点 ${selectedProject.value.test_point_count ?? 0}`,
    },
    { label: "描述", value: selectedProject.value.description ?? "-" },
  ];
});

const releaseEntries = computed(() =>
  releases.value.map((item) => ({
    label: item.release_code,
    value: `${item.release_name} / ${item.status}`,
  })),
);

const moduleEntries = computed(() =>
  modules.value.map((item) => ({
    label: item.module_code,
    value: `${item.module_name} / ${item.status}`,
  })),
);

const environmentEntries = computed(() =>
  environments.value.map((item) => ({
    label: item.env_code,
    value: `${item.env_name} / ${item.env_type} / ${item.status}`,
  })),
);

const releaseRows = computed(() =>
  releases.value.map((item) => ({
    release_id: item.release_id,
    release_code: item.release_code,
    release_name: item.release_name,
    status: item.status,
  })),
);

const moduleRows = computed(() =>
  modules.value.map((item) => ({
    module_id: item.module_id,
    module_code: item.module_code,
    module_name: item.module_name,
    status: item.status,
  })),
);

const environmentRows = computed(() =>
  environments.value.map((item) => ({
    environment_id: item.environment_id,
    env_code: item.env_code,
    env_name: item.env_name,
    env_type: item.env_type,
    status: item.status,
  })),
);

function applySuggestedProjectDraft() {
  Object.assign(form, createProjectDraft());
}

function hydrateProjectEditForm(projectId: number) {
  const current = workspace.projects.find((item) => item.project_id === projectId);
  if (!current) {
    return;
  }
  projectEditForm.project_name = current.project_name;
  projectEditForm.owner_id = current.owner_id ?? workspace.users[0]?.user_id ?? 1;
  projectEditForm.status = current.status;
  projectEditForm.description = current.description ?? "";
}

onMounted(async () => {
  if (!workspace.projects.length && !workspace.loading) {
    await workspace.bootstrap();
  }

  applySuggestedProjectDraft();
  if (workspace.projects[0]) {
    selectedProjectId.value = workspace.projects[0].project_id;
    hydrateProjectEditForm(workspace.projects[0].project_id);
    await loadProjectResources(workspace.projects[0].project_id);
  }
});

watch(selectedProjectId, (projectId) => {
  if (projectId) {
    hydrateProjectEditForm(projectId);
    void loadProjectResources(projectId);
  }
});

function selectProject(row: Record<string, string | number | null | undefined>) {
  selectedProjectId.value = Number(row.project_id);
}

async function loadProjectResources(projectId: number) {
  const [releaseItems, moduleItems, environmentItems] = await Promise.all([
    backendApi.getProjectReleases(projectId),
    backendApi.getProjectModules(projectId),
    backendApi.getProjectEnvironments(projectId),
  ]);
  releases.value = releaseItems;
  modules.value = moduleItems;
  environments.value = environmentItems;
  selectedReleaseId.value = releaseItems[0]?.release_id ?? null;
  selectedModuleId.value = moduleItems[0]?.module_id ?? null;
  selectedEnvironmentId.value = environmentItems[0]?.environment_id ?? null;
}

function selectRelease(releaseId: number) {
  selectedReleaseId.value = releaseId;
  const current = releases.value.find((item) => item.release_id === releaseId);
  if (current) {
    releaseForm.release_code = current.release_code;
    releaseForm.release_name = current.release_name;
  }
}

function selectModule(moduleId: number) {
  selectedModuleId.value = moduleId;
  const current = modules.value.find((item) => item.module_id === moduleId);
  if (current) {
    moduleForm.module_code = current.module_code;
    moduleForm.module_name = current.module_name;
  }
}

function selectEnvironment(environmentId: number) {
  selectedEnvironmentId.value = environmentId;
  const current = environments.value.find((item) => item.environment_id === environmentId);
  if (current) {
    environmentForm.env_code = current.env_code;
    environmentForm.env_name = current.env_name;
    environmentForm.env_type = current.env_type;
    environmentForm.base_url = "";
  }
}

async function submit() {
  const validation = firstInvalid(
    requiredText(form.project_code, "项目编码"),
    requiredText(form.project_name, "项目名称"),
    positiveNumber(form.owner_id, "负责人 ID"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善项目表单", "error");
    return;
  }

  const normalizedCode = form.project_code.trim().toUpperCase();
  const duplicated = workspace.projects.some((item) => item.project_code.toUpperCase() === normalizedCode);
  if (duplicated) {
    workspace.setActionFeedback("项目编码已存在，请更换后重试", "error");
    applySuggestedProjectDraft();
    return;
  }

  const result = await workspace.createProject({ ...form });
  if (result?.project_id) {
    selectedProjectId.value = result.project_id;
    applySuggestedProjectDraft();
  }
}

async function updateProject() {
  if (!selectedProjectId.value) {
    return;
  }
  const validation = firstInvalid(
    requiredText(projectEditForm.project_name, "项目名称"),
    positiveNumber(projectEditForm.owner_id, "负责人 ID"),
    requiredText(projectEditForm.status, "状态"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善项目编辑表单", "error");
    return;
  }
  const result = await workspace.updateProject(selectedProjectId.value, {
    project_name: projectEditForm.project_name.trim(),
    owner_id: projectEditForm.owner_id,
    status: projectEditForm.status,
    description: projectEditForm.description.trim() || undefined,
  });
  if (result?.project_id) {
    hydrateProjectEditForm(result.project_id);
  }
}

async function createOwner() {
  const validation = firstInvalid(
    requiredText(ownerForm.username, "用户名"),
    requiredText(ownerForm.display_name, "显示名"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善负责人表单", "error");
    return;
  }

  const result = await workspace.createUser({
    username: ownerForm.username.trim(),
    display_name: ownerForm.display_name.trim(),
    email: ownerForm.email.trim() || undefined,
  });
  if (result?.user_id) {
    form.owner_id = result.user_id;
    ownerForm.username = "";
    ownerForm.display_name = "";
    ownerForm.email = "";
  }
}

async function createRelease() {
  if (!selectedProjectId.value) {
    return;
  }
  const validation = firstInvalid(
    requiredText(releaseForm.release_code, "发版编码"),
    requiredText(releaseForm.release_name, "发版名称"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善发版表单", "error");
    return;
  }
  const result = await workspace.createProjectRelease(selectedProjectId.value, {
    release_code: releaseForm.release_code.trim(),
    release_name: releaseForm.release_name.trim(),
  });
  if (result?.release_id) {
    await loadProjectResources(selectedProjectId.value);
    releaseForm.release_code = "";
    releaseForm.release_name = "";
  }
}

async function updateRelease() {
  if (!selectedProjectId.value || !selectedReleaseId.value) {
    return;
  }
  const validation = firstInvalid(requiredText(releaseForm.release_name, "发版名称"));
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善发版表单", "error");
    return;
  }
  await workspace.updateProjectRelease(selectedProjectId.value, selectedReleaseId.value, {
    release_name: releaseForm.release_name.trim(),
  });
  await loadProjectResources(selectedProjectId.value);
}

async function deleteRelease() {
  if (!selectedProjectId.value || !selectedReleaseId.value) {
    return;
  }
  await workspace.deleteProjectRelease(selectedProjectId.value, selectedReleaseId.value);
  await loadProjectResources(selectedProjectId.value);
}

async function createModule() {
  if (!selectedProjectId.value) {
    return;
  }
  const validation = firstInvalid(
    requiredText(moduleForm.module_code, "模块编码"),
    requiredText(moduleForm.module_name, "模块名称"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善模块表单", "error");
    return;
  }
  const result = await workspace.createProjectModule(selectedProjectId.value, {
    module_code: moduleForm.module_code.trim(),
    module_name: moduleForm.module_name.trim(),
  });
  if (result?.module_id) {
    await loadProjectResources(selectedProjectId.value);
    moduleForm.module_code = "";
    moduleForm.module_name = "";
  }
}

async function updateModule() {
  if (!selectedProjectId.value || !selectedModuleId.value) {
    return;
  }
  const validation = firstInvalid(requiredText(moduleForm.module_name, "模块名称"));
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善模块表单", "error");
    return;
  }
  await workspace.updateProjectModule(selectedProjectId.value, selectedModuleId.value, {
    module_name: moduleForm.module_name.trim(),
  });
  await loadProjectResources(selectedProjectId.value);
}

async function deleteModule() {
  if (!selectedProjectId.value || !selectedModuleId.value) {
    return;
  }
  await workspace.deleteProjectModule(selectedProjectId.value, selectedModuleId.value);
  await loadProjectResources(selectedProjectId.value);
}

async function createEnvironment() {
  if (!selectedProjectId.value) {
    return;
  }
  const validation = firstInvalid(
    requiredText(environmentForm.env_code, "环境编码"),
    requiredText(environmentForm.env_name, "环境名称"),
    requiredText(environmentForm.env_type, "环境类型"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善环境表单", "error");
    return;
  }
  const result = await workspace.createProjectEnvironment(selectedProjectId.value, {
    env_code: environmentForm.env_code.trim(),
    env_name: environmentForm.env_name.trim(),
    env_type: environmentForm.env_type.trim(),
    base_url: environmentForm.base_url.trim() || undefined,
  });
  if (result?.environment_id) {
    await loadProjectResources(selectedProjectId.value);
    environmentForm.env_code = "";
    environmentForm.env_name = "";
    environmentForm.env_type = "TEST";
    environmentForm.base_url = "";
  }
}

async function updateEnvironment() {
  if (!selectedProjectId.value || !selectedEnvironmentId.value) {
    return;
  }
  const validation = firstInvalid(
    requiredText(environmentForm.env_name, "环境名称"),
    requiredText(environmentForm.env_type, "环境类型"),
  );
  if (!validation.valid) {
    workspace.setActionFeedback(validation.message ?? "请完善环境表单", "error");
    return;
  }
  await workspace.updateProjectEnvironment(selectedProjectId.value, selectedEnvironmentId.value, {
    env_name: environmentForm.env_name.trim(),
    env_type: environmentForm.env_type.trim(),
    base_url: environmentForm.base_url.trim() || undefined,
  });
  await loadProjectResources(selectedProjectId.value);
}

async function deleteEnvironment() {
  if (!selectedProjectId.value || !selectedEnvironmentId.value) {
    return;
  }
  await workspace.deleteProjectEnvironment(selectedProjectId.value, selectedEnvironmentId.value);
  await loadProjectResources(selectedProjectId.value);
}
</script>
