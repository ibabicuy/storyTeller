import type {
  ArcListItemResponse,
  ArcResponse,
  AutosaveProjectRequest,
  CuratedCharacterMergeRequest,
  CuratedRecordDetailResponse,
  CuratedRecordListItemResponse,
  CuratedRecordUpdateRequest,
  CuratedRelationshipUpdateRequest,
  CreateProjectTextRequest,
  CreateProjectUploadRequest,
  ExplorationCharacterDetailResponse,
  ExplorationCharacterListResponse,
  ExplorationQueryParams,
  ExplorationRelationshipListResponse,
  ExplorationSearchResponse,
  ExplorationTimelineResponse,
  ProcessingStatusResponse,
  ProjectOverviewResponse,
} from "./contracts";

const RECENT_PROJECTS_KEY = "storyteller.recent-projects";

function getApiBaseUrl() {
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8001";
}

export function normalizeProjectRoute(route: string): string {
  if (typeof window === "undefined") {
    return route;
  }

  try {
    const url = new URL(route, window.location.origin);
    return `${url.pathname}${url.search}${url.hash}`;
  } catch {
    return route;
  }
}

async function requestJson<T>(input: RequestInfo | URL, init?: RequestInit): Promise<T> {
  const response = await fetch(input, init);
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed with status ${response.status}`);
  }
  return (await response.json()) as T;
}

function projectsEndpoint() {
  return `${getApiBaseUrl()}/api/projects`;
}

function explorationSearchParams(params: ExplorationQueryParams) {
  const searchParams = new URLSearchParams();
  if (params.q) {
    searchParams.set("q", params.q);
  }
  if (params.character) {
    searchParams.set("character", params.character);
  }
  if (params.location) {
    searchParams.set("location", params.location);
  }
  if (params.section) {
    searchParams.set("section", params.section);
  }
  if (params.spoilerBoundary) {
    searchParams.set("spoilerBoundary", params.spoilerBoundary);
  }
  const query = searchParams.toString();
  return query ? `?${query}` : "";
}

export function cacheRecentProject(project: ProjectOverviewResponse) {
  if (typeof window === "undefined") {
    return;
  }

  const normalizedProject = {
    ...project,
    overviewRoute: normalizeProjectRoute(project.overviewRoute),
  };
  const current = readRecentProjects().filter((entry) => entry.projectId !== project.projectId);
  const next = [normalizedProject, ...current].slice(0, 10);
  window.localStorage.setItem(RECENT_PROJECTS_KEY, JSON.stringify(next));
}

export function readRecentProjects(): ProjectOverviewResponse[] {
  if (typeof window === "undefined") {
    return [];
  }

  const stored = window.localStorage.getItem(RECENT_PROJECTS_KEY);
  if (!stored) {
    return [];
  }

  try {
    const parsed = JSON.parse(stored) as ProjectOverviewResponse[];
    return Array.isArray(parsed)
      ? parsed.map((project) => ({
          ...project,
          overviewRoute: normalizeProjectRoute(project.overviewRoute),
        }))
      : [];
  } catch {
    return [];
  }
}

export async function createProjectFromText(
  payload: CreateProjectTextRequest,
): Promise<ProjectOverviewResponse> {
  const project = await requestJson<ProjectOverviewResponse>(projectsEndpoint(), {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  cacheRecentProject(project);
  return project;
}

export async function createProjectFromUpload(
  input: CreateProjectUploadRequest,
): Promise<ProjectOverviewResponse> {
  const formData = new FormData();
  formData.set("title", input.title);
  formData.set("description", input.description);
  formData.set("sourceKind", input.sourceKind);
  formData.set("storyFile", input.storyFile);

  const project = await requestJson<ProjectOverviewResponse>(`${projectsEndpoint()}/upload`, {
    method: "POST",
    body: formData,
  });
  cacheRecentProject(project);
  return project;
}

export async function autosaveProject(
  projectId: string,
  payload: AutosaveProjectRequest,
): Promise<ProjectOverviewResponse> {
  const project = await requestJson<ProjectOverviewResponse>(`${projectsEndpoint()}/${projectId}/autosave`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
  cacheRecentProject(project);
  return project;
}

export async function listProjects(): Promise<ProjectOverviewResponse[]> {
  return requestJson<ProjectOverviewResponse[]>(projectsEndpoint());
}

export async function getProject(projectId: string): Promise<ProjectOverviewResponse> {
  const project = await requestJson<ProjectOverviewResponse>(`${projectsEndpoint()}/${projectId}`);
  cacheRecentProject(project);
  return project;
}

export async function getProcessingStatus(projectId: string): Promise<ProcessingStatusResponse> {
  return requestJson<ProcessingStatusResponse>(`${projectsEndpoint()}/${projectId}/processing-status`);
}

export async function reprocessProject(projectId: string): Promise<ProcessingStatusResponse> {
  return requestJson<ProcessingStatusResponse>(`${projectsEndpoint()}/${projectId}/processing-runs`, {
    method: "POST",
  });
}

export async function getProjectCurationCharacters(
  projectId: string,
): Promise<CuratedRecordListItemResponse[]> {
  return requestJson<CuratedRecordListItemResponse[]>(
    `${projectsEndpoint()}/${projectId}/curation/characters`,
  );
}

export async function getProjectCurationEvents(
  projectId: string,
): Promise<CuratedRecordListItemResponse[]> {
  return requestJson<CuratedRecordListItemResponse[]>(
    `${projectsEndpoint()}/${projectId}/curation/events`,
  );
}

export async function getProjectCurationCharacterDetail(
  projectId: string,
  recordId: string,
): Promise<CuratedRecordDetailResponse> {
  return requestJson<CuratedRecordDetailResponse>(
    `${projectsEndpoint()}/${projectId}/curation/characters/${recordId}`,
  );
}

export async function getProjectCurationEventDetail(
  projectId: string,
  recordId: string,
): Promise<CuratedRecordDetailResponse> {
  return requestJson<CuratedRecordDetailResponse>(
    `${projectsEndpoint()}/${projectId}/curation/events/${recordId}`,
  );
}

export async function updateProjectCurationCharacter(
  projectId: string,
  recordId: string,
  payload: CuratedRecordUpdateRequest,
): Promise<CuratedRecordDetailResponse> {
  return requestJson<CuratedRecordDetailResponse>(
    `${projectsEndpoint()}/${projectId}/curation/characters/${recordId}`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );
}

export async function updateProjectCurationEvent(
  projectId: string,
  recordId: string,
  payload: CuratedRecordUpdateRequest,
): Promise<CuratedRecordDetailResponse> {
  return requestJson<CuratedRecordDetailResponse>(
    `${projectsEndpoint()}/${projectId}/curation/events/${recordId}`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );
}

export async function mergeProjectCurationCharacters(
  projectId: string,
  payload: CuratedCharacterMergeRequest,
): Promise<CuratedRecordDetailResponse> {
  return requestJson<CuratedRecordDetailResponse>(
    `${projectsEndpoint()}/${projectId}/curation/characters/merge`,
    {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );
}

export async function updateProjectCurationCharacterRelationship(
  projectId: string,
  recordId: string,
  relationshipId: string,
  payload: CuratedRelationshipUpdateRequest,
): Promise<CuratedRecordDetailResponse> {
  return requestJson<CuratedRecordDetailResponse>(
    `${projectsEndpoint()}/${projectId}/curation/characters/${recordId}/relationships/${relationshipId}`,
    {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    },
  );
}

export async function deleteProjectCurationCharacterRelationship(
  projectId: string,
  recordId: string,
  relationshipId: string,
): Promise<CuratedRecordDetailResponse> {
  return requestJson<CuratedRecordDetailResponse>(
    `${projectsEndpoint()}/${projectId}/curation/characters/${recordId}/relationships/${relationshipId}`,
    {
      method: "DELETE",
    },
  );
}

export async function getProjectExplorationCharacters(
  projectId: string,
  params: ExplorationQueryParams,
): Promise<ExplorationCharacterListResponse> {
  return requestJson<ExplorationCharacterListResponse>(
    `${projectsEndpoint()}/${projectId}/exploration/characters${explorationSearchParams(params)}`,
  );
}

export async function getProjectExplorationCharacterDetail(
  projectId: string,
  recordId: string,
): Promise<ExplorationCharacterDetailResponse> {
  return requestJson<ExplorationCharacterDetailResponse>(
    `${projectsEndpoint()}/${projectId}/exploration/characters/${recordId}`,
  );
}

export async function getProjectExplorationTimeline(
  projectId: string,
  params: ExplorationQueryParams,
): Promise<ExplorationTimelineResponse> {
  return requestJson<ExplorationTimelineResponse>(
    `${projectsEndpoint()}/${projectId}/exploration/timeline${explorationSearchParams(params)}`,
  );
}

export async function getProjectExplorationSearch(
  projectId: string,
  params: ExplorationQueryParams,
): Promise<ExplorationSearchResponse> {
  return requestJson<ExplorationSearchResponse>(
    `${projectsEndpoint()}/${projectId}/exploration/search${explorationSearchParams(params)}`,
  );
}

export async function getProjectExplorationRelationships(
  projectId: string,
  params: ExplorationQueryParams,
): Promise<ExplorationRelationshipListResponse> {
  return requestJson<ExplorationRelationshipListResponse>(
    `${projectsEndpoint()}/${projectId}/exploration/relationships${explorationSearchParams(params)}`,
  );
}

export async function listArcs(projectId: string): Promise<ArcListItemResponse[]> {
  return requestJson<ArcListItemResponse[]>(`${projectsEndpoint()}/${projectId}/arcs`);
}

export async function getArc(projectId: string, arcId: string): Promise<ArcResponse> {
  return requestJson<ArcResponse>(`${projectsEndpoint()}/${projectId}/arcs/${arcId}`);
}

export async function createArc(
  projectId: string,
  payload: { name: string; description?: string },
): Promise<ArcResponse> {
  return requestJson<ArcResponse>(`${projectsEndpoint()}/${projectId}/arcs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function updateArc(
  projectId: string,
  arcId: string,
  payload: { name?: string; description?: string },
): Promise<ArcResponse> {
  return requestJson<ArcResponse>(`${projectsEndpoint()}/${projectId}/arcs/${arcId}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function deleteArc(projectId: string, arcId: string): Promise<void> {
  const response = await fetch(
    `${getApiBaseUrl()}/api/projects/${projectId}/arcs/${arcId}`,
    { method: "DELETE" },
  );
  if (!response.ok && response.status !== 204) {
    throw new Error(await response.text());
  }
}

export async function addEventToArc(
  projectId: string,
  arcId: string,
  payload: { eventId: string },
): Promise<ArcResponse> {
  return requestJson<ArcResponse>(
    `${projectsEndpoint()}/${projectId}/arcs/${arcId}/events`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    },
  );
}

export async function removeEventFromArc(
  projectId: string,
  arcId: string,
  eventId: string,
): Promise<ArcResponse> {
  return requestJson<ArcResponse>(
    `${projectsEndpoint()}/${projectId}/arcs/${arcId}/events/${eventId}`,
    { method: "DELETE" },
  );
}
