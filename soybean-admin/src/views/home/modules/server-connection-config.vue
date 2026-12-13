<script setup lang="ts">
import QRCode from 'qrcode';
import { computed, onMounted, onUnmounted, ref, watch } from 'vue';
import { useI18n } from 'vue-i18n';
import { fetchServerConfig, fetchServerConnectivity, fetchSaveServerConfig } from '@/service/api/home';
import { useAuthStore } from '@/store/modules/auth';

defineOptions({
  name: 'ServerConnectionConfig'
});

const authStore = useAuthStore();
const isAdmin = computed(() => authStore.userInfo.roles.includes('R_SUPER'));

type ConfigKey = 'idServer' | 'relayServer' | 'apiServer' | 'key';

interface ConfigFieldMeta {
  key: ConfigKey;
  labelKey: string;
  placeholderKey: string;
}

interface ConfigItem {
  key: ConfigKey;
  label: string;
  value: string;
  placeholder?: string;
  source: 'env' | 'config' | 'inferred' | 'empty';
}

type ConfigLoadSource = 'remote' | 'memory-cache' | 'session-cache' | '';
type ConfigValueSource = 'env' | 'config' | 'inferred' | 'empty';
type ConnectivityStatus = 'idle' | Api.Home.ServerConnectivityItem['status'];
type ConnectivityCheckSource = 'remote' | 'cache';

function parseTtlMs(raw: string | undefined, fallback: number) {
  const parsed = Number(raw);
  if (!Number.isFinite(parsed)) return fallback;
  if (parsed < 1000) return fallback;
  return Math.floor(parsed);
}

const SERVER_CONFIG_CACHE_TTL_MS = parseTtlMs(import.meta.env.VITE_SERVER_CONFIG_CACHE_TTL_MS, 30 * 1000);
const SERVER_CONFIG_CACHE_KEY = 'home.server-config-cache.v1';
const CONNECTIVITY_CACHE_KEY = 'home.server-connectivity-cache.v1';
const CONNECTIVITY_CACHE_TTL_MS = parseTtlMs(import.meta.env.VITE_SERVER_CONNECTIVITY_CACHE_TTL_MS, 10 * 1000);
let serverConfigCache: Api.Home.ServerConfig | null = null;
let serverConfigCacheAt = 0;
let serverConfigInFlight: Promise<Api.Home.ServerConfig | null> | null = null;
let connectivityCache: Partial<Api.Home.ServerConnectivity> | null = null;
let connectivityCacheAt = 0;

const CONFIG_FIELDS: ConfigFieldMeta[] = [
  {
    key: 'idServer',
    labelKey: 'page.home.serverConfig.idServer',
    placeholderKey: 'page.home.serverConfig.idServerPlaceholder'
  },
  {
    key: 'relayServer',
    labelKey: 'page.home.serverConfig.relayServer',
    placeholderKey: 'page.home.serverConfig.relayServerPlaceholder'
  },
  {
    key: 'apiServer',
    labelKey: 'page.home.serverConfig.apiServer',
    placeholderKey: 'page.home.serverConfig.apiServerPlaceholder'
  },
  {
    key: 'key',
    labelKey: 'page.home.serverConfig.key',
    placeholderKey: 'page.home.serverConfig.keyPlaceholder'
  }
];
const REQUIRED_KEYS = new Set<ConfigKey>(['key']);

const { t } = useI18n();

const config = ref<Api.Home.ServerConfig>({
  idServer: '',
  relayServer: '',
  apiServer: '',
  key: ''
});
const loading = ref(false);
const saving = ref(false);
const editing = ref(false);
const editConfig = ref<Api.Home.ServerConfig>({
  idServer: '',
  relayServer: '',
  apiServer: '',
  key: ''
});
const checkingConnectivity = ref(false);
const checkingConnectivityKey = ref<ConfigKey | ''>('');
const loadError = ref('');
const showKey = ref(false);
const qrModalVisible = ref(false);
const qrLoading = ref(false);
const qrImageUrl = ref('');
const qrPayload = ref('');
const lastLoadedAt = ref(0);
const lastLoadSource = ref<ConfigLoadSource>('');
const lastConnectivityCheckedAt = ref(0);
const lastConnectivityCheckSource = ref<ConnectivityCheckSource | ''>('');
const nowTick = ref(Date.now());
let tickTimer: ReturnType<typeof setInterval> | null = null;
let latestLoadRequestId = 0;
const connectivity = ref<
  Record<ConfigKey, { status: ConnectivityStatus; message: string; target: string; durationMs?: number }>
>({
  idServer: { status: 'idle', message: '', target: '' },
  relayServer: { status: 'idle', message: '', target: '' },
  apiServer: { status: 'idle', message: '', target: '' },
  key: { status: 'idle', message: '', target: '' }
});

function applyConnectivityPatch(patch: Partial<Api.Home.ServerConnectivity>) {
  const next = { ...connectivity.value };
  if (patch.idServer) next.idServer = patch.idServer;
  if (patch.relayServer) next.relayServer = patch.relayServer;
  if (patch.apiServer) next.apiServer = patch.apiServer;
  if (patch.key) next.key = patch.key;
  connectivity.value = next;
}

function mergeConnectivityCache(patch: Partial<Api.Home.ServerConnectivity>) {
  connectivityCache = {
    ...(connectivityCache || {}),
    ...patch
  };
}

function resetConnectivityState() {
  connectivity.value = {
    idServer: { status: 'idle', message: '', target: '' },
    relayServer: { status: 'idle', message: '', target: '' },
    apiServer: { status: 'idle', message: '', target: '' },
    key: { status: 'idle', message: '', target: '' }
  };
  connectivityCache = null;
  connectivityCacheAt = 0;
  lastConnectivityCheckedAt.value = 0;
  lastConnectivityCheckSource.value = '';
}

function normalizeServerConfig(data: Api.Home.ServerConfig): Api.Home.ServerConfig {
  const sources = data.sources || {};
  return {
    idServer: (data.idServer || '').trim(),
    relayServer: (data.relayServer || '').trim(),
    apiServer: (data.apiServer || '').trim(),
    key: (data.key || '').trim(),
    sources: {
      idServer: sources.idServer || 'empty',
      relayServer: sources.relayServer || 'empty',
      apiServer: sources.apiServer || 'empty',
      key: sources.key || 'empty'
    }
  };
}

function readSessionCache() {
  if (typeof window === 'undefined') return;
  try {
    const raw = window.sessionStorage.getItem(SERVER_CONFIG_CACHE_KEY);
    if (!raw) return;
    const parsed = JSON.parse(raw) as { at?: number; data?: Api.Home.ServerConfig };
    if (!parsed?.at || !parsed?.data) return;
    if (Date.now() - parsed.at >= SERVER_CONFIG_CACHE_TTL_MS) return;
    serverConfigCache = normalizeServerConfig(parsed.data);
    serverConfigCacheAt = parsed.at;
  } catch {
    window.sessionStorage.removeItem(SERVER_CONFIG_CACHE_KEY);
  }
}

function writeSessionCache(data: Api.Home.ServerConfig) {
  if (typeof window === 'undefined') return;
  try {
    window.sessionStorage.setItem(SERVER_CONFIG_CACHE_KEY, JSON.stringify({ at: serverConfigCacheAt, data }));
  } catch {
    // ignore quota/private mode errors
  }
}

function readConnectivitySessionCache() {
  if (typeof window === 'undefined') return;
  try {
    const raw = window.sessionStorage.getItem(CONNECTIVITY_CACHE_KEY);
    if (!raw) return;
    const parsed = JSON.parse(raw) as { at?: number; data?: Partial<Api.Home.ServerConnectivity> };
    if (!parsed?.at || !parsed?.data) return;
    if (Date.now() - parsed.at >= CONNECTIVITY_CACHE_TTL_MS) return;
    connectivityCache = parsed.data;
    connectivityCacheAt = parsed.at;
  } catch {
    window.sessionStorage.removeItem(CONNECTIVITY_CACHE_KEY);
  }
}

function writeConnectivitySessionCache(data: Partial<Api.Home.ServerConnectivity>) {
  if (typeof window === 'undefined') return;
  try {
    window.sessionStorage.setItem(CONNECTIVITY_CACHE_KEY, JSON.stringify({ at: connectivityCacheAt, data }));
  } catch {
    // ignore quota/private mode errors
  }
}

function clearServerConfigCache() {
  serverConfigCache = null;
  serverConfigCacheAt = 0;
  if (typeof window === 'undefined') return;
  try {
    window.sessionStorage.removeItem(SERVER_CONFIG_CACHE_KEY);
    window.sessionStorage.removeItem(CONNECTIVITY_CACHE_KEY);
  } catch {
    // ignore
  }
}

async function requestServerConfig() {
  if (!serverConfigInFlight) {
    serverConfigInFlight = (async () => {
      const res = await fetchServerConfig();
      return res.data ? normalizeServerConfig(res.data) : null;
    })().finally(() => {
      serverConfigInFlight = null;
    });
  }
  return serverConfigInFlight;
}

const items = computed<ConfigItem[]>(() =>
  CONFIG_FIELDS.map(field => ({
    key: field.key,
    label: t(field.labelKey),
    value: config.value[field.key],
    placeholder: t(field.placeholderKey),
    source: (config.value.sources?.[field.key] || 'empty') as ConfigValueSource
  }))
);

const maskedKeyValue = computed(() => {
  const value = config.value.key;
  if (!value) return '';
  return '*'.repeat(Math.min(Math.max(value.length, 8), 64));
});

const missingKeys = computed(() =>
  items.value.filter(item => REQUIRED_KEYS.has(item.key) && !item.value.trim()).map(item => item.label)
);

const hasMissingRequired = computed(() => Boolean(missingKeys.value.length));
const canCopyAll = computed(() => !loading.value && !loadError.value && !hasMissingRequired.value);
const connectivityStats = computed(() => {
  const list = Object.values(connectivity.value);
  return {
    ok: list.filter(item => item.status === 'ok').length,
    error: list.filter(item => item.status === 'error').length,
    skip: list.filter(item => item.status === 'skip').length,
    checked: list.some(item => item.status !== 'idle')
  };
});

readSessionCache();
if (serverConfigCache) {
  config.value = serverConfigCache;
  lastLoadedAt.value = serverConfigCacheAt;
  lastLoadSource.value = 'session-cache';
}
readConnectivitySessionCache();
if (connectivityCache) {
  applyConnectivityPatch(connectivityCache);
  lastConnectivityCheckedAt.value = connectivityCacheAt;
  lastConnectivityCheckSource.value = 'cache';
}

const sourceLabel = computed(() => {
  if (!lastLoadSource.value) return '';
  return t(`page.home.serverConfig.sourceType.${lastLoadSource.value}`);
});

const lastUpdatedText = computed(() => {
  if (!lastLoadedAt.value) return '';
  try {
    return new Date(lastLoadedAt.value).toLocaleString();
  } catch {
    return '';
  }
});

const lastUpdatedAgeText = computed(() => {
  if (!lastLoadedAt.value) return '';
  const sec = Math.max(0, Math.floor((nowTick.value - lastLoadedAt.value) / 1000));
  return t('page.home.serverConfig.ageSeconds', { seconds: sec });
});

const connectivityCheckSourceLabel = computed(() => {
  if (!lastConnectivityCheckSource.value) return '';
  return t(`page.home.serverConfig.connectivity.checkSourceType.${lastConnectivityCheckSource.value}`);
});

const cacheTtlHint = computed(() =>
  t('page.home.serverConfig.cacheTtlHint', {
    configSeconds: Math.floor(SERVER_CONFIG_CACHE_TTL_MS / 1000),
    connectivitySeconds: Math.floor(CONNECTIVITY_CACHE_TTL_MS / 1000)
  })
);

const lastConnectivityCheckedText = computed(() => {
  if (!lastConnectivityCheckedAt.value) return '';
  try {
    return new Date(lastConnectivityCheckedAt.value).toLocaleString();
  } catch {
    return '';
  }
});

const lastConnectivityCheckedAgeText = computed(() => {
  if (!lastConnectivityCheckedAt.value) return '';
  const sec = Math.max(0, Math.floor((nowTick.value - lastConnectivityCheckedAt.value) / 1000));
  return t('page.home.serverConfig.ageSeconds', { seconds: sec });
});

function getDisplayValue(item: ConfigItem) {
  if (item.key === 'key' && !showKey.value) {
    return maskedKeyValue.value;
  }
  return item.value;
}

function getFieldSourceLabel(source: ConfigValueSource) {
  return t(`page.home.serverConfig.sourceType.${source}`);
}

function getFieldSourceHint(source: ConfigValueSource) {
  return t(`page.home.serverConfig.sourceHint.${source}`);
}

function getConnectivityLabel(status: ConnectivityStatus) {
  return t(`page.home.serverConfig.connectivity.status.${status}`);
}

function getConnectivityClass(status: ConnectivityStatus) {
  if (status === 'ok') return 'is-ok';
  if (status === 'error') return 'is-error';
  if (status === 'skip') return 'is-skip';
  return 'is-idle';
}

function getConnectivityHint(item: ConfigItem) {
  const state = connectivity.value[item.key];
  if (!state || state.status === 'idle') {
    return t('page.home.serverConfig.connectivity.notChecked');
  }

  const parts = [state.message];
  if (state.target) {
    parts.push(`${t('page.home.serverConfig.connectivity.target')}: ${state.target}`);
  }
  if (typeof state.durationMs === 'number') {
    parts.push(`${t('page.home.serverConfig.connectivity.duration')}: ${state.durationMs}ms`);
  }
  return parts.join(' | ');
}

function fallbackCopyText(text: string) {
  const textarea = document.createElement('textarea');
  textarea.value = text;
  textarea.style.position = 'fixed';
  textarea.style.opacity = '0';
  document.body.appendChild(textarea);
  textarea.focus();
  textarea.select();
  document.execCommand('copy');
  document.body.removeChild(textarea);
}

async function writeClipboardText(text: string) {
  if (navigator.clipboard?.writeText) {
    await navigator.clipboard.writeText(text);
    return;
  }
  fallbackCopyText(text);
}

async function copyValue(value: string, label: string) {
  if (!value) {
    window.$message?.warning(t('page.home.serverConfig.copyEmpty', { label }));
    return;
  }

  try {
    await writeClipboardText(value);
    window.$message?.success(t('page.home.serverConfig.copySuccess', { label }));
  } catch {
    try {
      fallbackCopyText(value);
      window.$message?.success(t('page.home.serverConfig.copySuccess', { label }));
    } catch {
      window.$message?.error(t('page.home.serverConfig.copyFailed', { label }));
    }
  }
}

function buildClientConfigText() {
  return items.value.map(item => `${item.label}: ${item.value || '-'}`).join('\n');
}

function buildRustDeskTemplateText() {
  const payload = JSON.stringify({
    host: config.value.idServer || '',
    relay: config.value.relayServer || '',
    api: config.value.apiServer || '',
    key: config.value.key || ''
  });
  const base64 = window.btoa(payload);
  return base64.split('').reverse().join('');
}

async function copyAllConfig() {
  if (hasMissingRequired.value) {
    window.$message?.warning(t('page.home.serverConfig.missingTip', { fields: missingKeys.value.join(' / ') }));
    return;
  }
  await copyValue(buildClientConfigText(), t('page.home.serverConfig.copyAll'));
}

async function copyRustDeskTemplate() {
  if (hasMissingRequired.value) {
    window.$message?.warning(t('page.home.serverConfig.missingTip', { fields: missingKeys.value.join(' / ') }));
    return;
  }
  await copyValue(buildRustDeskTemplateText(), t('page.home.serverConfig.copyTemplate'));
}

async function showRustDeskTemplateQr() {
  if (hasMissingRequired.value) {
    window.$message?.warning(t('page.home.serverConfig.missingTip', { fields: missingKeys.value.join(' / ') }));
    return;
  }

  qrLoading.value = true;
  qrModalVisible.value = true;
  qrImageUrl.value = '';
  qrPayload.value = buildRustDeskTemplateText();
  try {
    qrImageUrl.value = await QRCode.toDataURL(qrPayload.value, {
      errorCorrectionLevel: 'M',
      margin: 2,
      width: 320,
      color: {
        dark: '#111827',
        light: '#ffffffff'
      }
    });
  } catch {
    qrModalVisible.value = false;
    window.$message?.error(t('page.home.serverConfig.qrFailed'));
  } finally {
    qrLoading.value = false;
  }
}

async function copyQrPayload() {
  await copyValue(qrPayload.value, t('page.home.serverConfig.qrPayload'));
}

async function clearCacheAndReload() {
  clearServerConfigCache();
  resetConnectivityState();
  lastLoadedAt.value = 0;
  lastLoadSource.value = '';
  window.$message?.success(t('page.home.serverConfig.cacheCleared'));
  await loadServerConfig(true);
}

function clearConnectivityResults() {
  resetConnectivityState();
  window.$message?.success(t('page.home.serverConfig.connectivity.cleared'));
}

async function checkConnectivity() {
  if (checkingConnectivity.value) return;
  if (connectivityCache && Date.now() - connectivityCacheAt < CONNECTIVITY_CACHE_TTL_MS) {
    applyConnectivityPatch(connectivityCache);
    lastConnectivityCheckedAt.value = connectivityCacheAt;
    lastConnectivityCheckSource.value = 'cache';
    window.$message?.success(t('page.home.serverConfig.connectivity.checkedCached'));
    return;
  }

  checkingConnectivity.value = true;
  try {
    const res = await fetchServerConnectivity();
    if (!res.data) {
      window.$message?.warning(t('page.home.serverConfig.connectivity.checkFailed'));
      return;
    }

    applyConnectivityPatch(res.data);
    mergeConnectivityCache(res.data);
    connectivityCacheAt = Date.now();
    lastConnectivityCheckedAt.value = connectivityCacheAt;
    lastConnectivityCheckSource.value = 'remote';
    writeConnectivitySessionCache(res.data);
    window.$message?.success(t('page.home.serverConfig.connectivity.checked'));
  } catch {
    window.$message?.error(t('page.home.serverConfig.connectivity.checkFailed'));
  } finally {
    checkingConnectivity.value = false;
  }
}

async function checkConnectivityItem(target: ConfigKey) {
  if (checkingConnectivity.value || checkingConnectivityKey.value) return;

  checkingConnectivityKey.value = target;
  try {
    const res = await fetchServerConnectivity(target);
    if (!res.data?.[target]) {
      window.$message?.warning(t('page.home.serverConfig.connectivity.checkFailed'));
      return;
    }

    applyConnectivityPatch({ [target]: res.data[target] } as Partial<Api.Home.ServerConnectivity>);
    mergeConnectivityCache({ [target]: res.data[target] } as Partial<Api.Home.ServerConnectivity>);
    connectivityCacheAt = Date.now();
    lastConnectivityCheckedAt.value = connectivityCacheAt;
    lastConnectivityCheckSource.value = 'remote';
    if (connectivityCache) {
      writeConnectivitySessionCache(connectivityCache);
    }
    window.$message?.success(
      t('page.home.serverConfig.connectivity.checkedOne', { field: t(`page.home.serverConfig.${target}`) })
    );
  } catch {
    window.$message?.error(t('page.home.serverConfig.connectivity.checkFailed'));
  } finally {
    checkingConnectivityKey.value = '';
  }
}

function startEdit() {
  editConfig.value = { ...config.value };
  editing.value = true;
}

function cancelEdit() {
  editing.value = false;
}

async function saveConfig() {
  if (saving.value) return;
  saving.value = true;
  try {
    const { error } = await fetchSaveServerConfig({
      idServer: editConfig.value.idServer,
      relayServer: editConfig.value.relayServer,
      apiServer: editConfig.value.apiServer,
      key: editConfig.value.key
    });
    if (!error) {
      editing.value = false;
      clearServerConfigCache();
      resetConnectivityState();
      window.$message?.success(t('page.home.serverConfig.saveSuccess'));
      await loadServerConfig(true);
    }
  } finally {
    saving.value = false;
  }
}

async function loadServerConfig(force = false) {
  if (loading.value) return;

  if (!force && serverConfigCache && Date.now() - serverConfigCacheAt < SERVER_CONFIG_CACHE_TTL_MS) {
    config.value = serverConfigCache;
    loadError.value = '';
    lastLoadedAt.value = serverConfigCacheAt;
    lastLoadSource.value = 'memory-cache';
    return;
  }

  latestLoadRequestId += 1;
  const requestId = latestLoadRequestId;
  loading.value = true;
  loadError.value = '';
  try {
    const data = await requestServerConfig();
    if (requestId !== latestLoadRequestId) return;

    if (data) {
      config.value = data;
      serverConfigCache = data;
      serverConfigCacheAt = Date.now();
      lastLoadedAt.value = serverConfigCacheAt;
      lastLoadSource.value = 'remote';
      writeSessionCache(data);
      return;
    }
    loadError.value = t('page.home.serverConfig.fetchFailed');
  } catch {
    if (requestId !== latestLoadRequestId) return;
    loadError.value = t('page.home.serverConfig.fetchFailed');
  } finally {
    if (requestId === latestLoadRequestId) {
      loading.value = false;
    }
  }
}

onMounted(loadServerConfig);
onMounted(() => {
  tickTimer = setInterval(() => {
    nowTick.value = Date.now();
  }, 1000);
});
onUnmounted(() => {
  if (tickTimer) {
    clearInterval(tickTimer);
    tickTimer = null;
  }
});

watch(
  () => [config.value.idServer, config.value.relayServer, config.value.apiServer, config.value.key].join('|'),
  (next, prev) => {
    if (prev !== undefined && next !== prev) {
      resetConnectivityState();
    }
  }
);
</script>

<template>
  <NCard :bordered="false" size="small" class="server-config-card card-wrapper">
    <template #header>
      <div class="server-config-title">{{ t('page.home.serverConfig.title') }}</div>
    </template>
    <template #header-extra>
      <NSpace :size="8" wrap class="server-config-actions">
        <NButton size="small" :loading="saving" v-if="editing" @click="saveConfig">
          {{ t('common.confirm') }}
        </NButton>
        <NButton size="small" v-if="editing" @click="cancelEdit">
          {{ t('common.cancel') }}
        </NButton>
        <NButton size="small" v-if="!editing && isAdmin" :disabled="loading" @click="startEdit">
          {{ t('common.edit') }}
        </NButton>
        <NTooltip trigger="hover">
          <template #trigger>
            <NButton size="small" :loading="loading" @click="loadServerConfig(true)">
              {{ t('page.home.serverConfig.refresh') }}
            </NButton>
          </template>
          {{ cacheTtlHint }}
        </NTooltip>
        <NButton size="small" :disabled="loading" @click="clearCacheAndReload">
          {{ t('page.home.serverConfig.clearCacheReload') }}
        </NButton>
        <NButton size="small" :disabled="loading || checkingConnectivity" @click="clearConnectivityResults">
          {{ t('page.home.serverConfig.connectivity.clear') }}
        </NButton>
        <NButton size="small" :loading="checkingConnectivity" :disabled="loading" @click="checkConnectivity">
          {{ t('page.home.serverConfig.connectivity.check') }}
        </NButton>
        <NButton size="small" secondary :disabled="!canCopyAll" @click="copyRustDeskTemplate">
          {{ t('page.home.serverConfig.copyTemplate') }}
        </NButton>
        <NButton size="small" type="info" secondary :disabled="!canCopyAll" @click="showRustDeskTemplateQr">
          {{ t('page.home.serverConfig.showQr') }}
        </NButton>
        <NButton size="small" type="primary" secondary :disabled="!canCopyAll" @click="copyAllConfig">
          {{ t('page.home.serverConfig.copyAll') }}
        </NButton>
      </NSpace>
    </template>
    <NAlert type="info" :show-icon="false" class="mb-12px">
      {{ t('page.home.serverConfig.tip') }}
    </NAlert>
    <div v-if="sourceLabel || lastUpdatedText" class="config-meta mb-12px">
      <span v-if="sourceLabel">{{ t('page.home.serverConfig.source') }}: {{ sourceLabel }}</span>
      <span v-if="lastUpdatedText">
        {{ t('page.home.serverConfig.lastUpdated') }}: {{ lastUpdatedText }} ({{ lastUpdatedAgeText }})
      </span>
    </div>
    <div v-if="connectivityStats.checked" class="config-meta mb-12px">
      <span v-if="connectivityCheckSourceLabel">
        {{ t('page.home.serverConfig.connectivity.source') }}: {{ connectivityCheckSourceLabel }}
      </span>
      <span v-if="lastConnectivityCheckedText">
        {{ t('page.home.serverConfig.connectivity.lastChecked') }}: {{ lastConnectivityCheckedText }} ({{
          lastConnectivityCheckedAgeText
        }})
      </span>
      <span class="is-ok">{{ t('page.home.serverConfig.connectivity.status.ok') }}: {{ connectivityStats.ok }}</span>
      <span class="is-error">
        {{ t('page.home.serverConfig.connectivity.status.error') }}: {{ connectivityStats.error }}
      </span>
      <span class="is-skip">
        {{ t('page.home.serverConfig.connectivity.status.skip') }}: {{ connectivityStats.skip }}
      </span>
    </div>
    <NAlert v-if="loadError" type="warning" :show-icon="false" class="mb-12px">
      {{ loadError }}
    </NAlert>
    <NAlert v-else-if="!loading && hasMissingRequired" type="warning" :show-icon="false" class="mb-12px">
      {{ t('page.home.serverConfig.missingTip', { fields: missingKeys.join(' / ') }) }}
    </NAlert>
    <NSpace vertical :size="10">
      <div v-for="item in items" :key="item.key" class="config-row">
        <div class="config-label">{{ item.label }}</div>
        <div class="config-badges">
          <NTooltip trigger="hover">
            <template #trigger>
              <div class="config-label-source">{{ getFieldSourceLabel(item.source) }}</div>
            </template>
            {{ getFieldSourceHint(item.source) }}
          </NTooltip>
          <NTooltip trigger="hover">
            <template #trigger>
              <div class="config-label-source" :class="getConnectivityClass(connectivity[item.key].status)">
                {{ getConnectivityLabel(connectivity[item.key].status) }}
              </div>
            </template>
            {{ getConnectivityHint(item) }}
          </NTooltip>
        </div>
        <NInput
          v-if="editing"
          v-model:value="editConfig[item.key]"
          :placeholder="item.placeholder"
          :loading="loading"
          class="config-input"
        />
        <NInput
          v-else
          :value="getDisplayValue(item)"
          readonly
          :placeholder="item.placeholder"
          :loading="loading"
          class="config-input"
        />
        <div class="config-actions">
          <NButton
            v-if="!editing && item.key === 'key'"
            size="small"
            :disabled="loading || !item.value"
            @click="showKey = !showKey"
          >
            {{ t(showKey ? 'page.home.serverConfig.hide' : 'page.home.serverConfig.show') }}
          </NButton>
          <NButton
            v-if="!editing"
            size="small"
            :loading="checkingConnectivityKey === item.key"
            :disabled="loading || checkingConnectivity"
            @click="checkConnectivityItem(item.key)"
          >
            {{ t('page.home.serverConfig.connectivity.checkOne') }}
          </NButton>
          <NButton v-if="!editing" size="small" :disabled="loading" @click="copyValue(item.value, item.label)">
            {{ t('page.home.serverConfig.copy') }}
          </NButton>
        </div>
      </div>
    </NSpace>
    <NModal v-model:show="qrModalVisible" preset="card" :title="t('page.home.serverConfig.qrTitle')" class="qr-modal">
      <NSpace vertical :size="12" align="center">
        <NSpin :show="qrLoading">
          <div class="qr-preview">
            <img v-if="qrImageUrl" :src="qrImageUrl" :alt="t('page.home.serverConfig.qrTitle')" class="qr-image" />
          </div>
        </NSpin>
        <div class="qr-tip">{{ t('page.home.serverConfig.qrTip') }}</div>
        <NInput :value="qrPayload" type="textarea" readonly :autosize="{ minRows: 2, maxRows: 4 }" class="qr-payload" />
        <NSpace :size="8" justify="center">
          <NButton size="small" secondary :disabled="!qrPayload" @click="copyQrPayload">
            {{ t('page.home.serverConfig.copyTemplate') }}
          </NButton>
          <NButton size="small" type="primary" secondary @click="qrModalVisible = false">
            {{ t('common.close') }}
          </NButton>
        </NSpace>
      </NSpace>
    </NModal>
  </NCard>
</template>

<style scoped>
.config-row {
  display: grid;
  grid-template-columns: 92px 84px minmax(0, 1fr) auto;
  gap: 8px;
  align-items: center;
}

.server-config-card :deep(.n-card-header) {
  flex-wrap: wrap;
  gap: 8px 12px;
}

.server-config-card :deep(.n-card-header__main) {
  min-width: 160px;
  flex: 1 1 160px;
}

.server-config-card :deep(.n-card-header__extra) {
  max-width: 100%;
  min-width: 0;
  margin-left: 0;
}

.server-config-actions {
  justify-content: flex-end;
}

.config-label {
  font-size: 12px;
  color: var(--n-text-color-2);
}

.config-input {
  min-width: 0;
}

.config-label-source {
  font-size: 12px;
  color: var(--n-text-color-3);
  white-space: nowrap;
}

.config-badges {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.config-label-source.is-ok {
  color: var(--n-success-color);
}

.config-label-source.is-error {
  color: var(--n-error-color);
}

.config-label-source.is-skip {
  color: var(--n-warning-color);
}

.config-actions {
  display: flex;
  min-width: 0;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: flex-end;
}

.config-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 12px;
  color: var(--n-text-color-3);
}

.qr-modal {
  width: min(420px, calc(100vw - 32px));
}

.qr-preview {
  display: grid;
  width: 336px;
  max-width: calc(100vw - 72px);
  min-height: 336px;
  place-items: center;
  border: 1px solid var(--n-border-color);
  border-radius: 8px;
  background: #fff;
}

.qr-image {
  width: 320px;
  max-width: calc(100vw - 88px);
  height: auto;
  display: block;
}

.qr-tip {
  max-width: 336px;
  color: var(--n-text-color-2);
  font-size: 13px;
  line-height: 1.6;
  text-align: center;
}

.qr-payload {
  width: 100%;
}

/* Keep card title horizontal and avoid character-by-character wrapping */
.server-config-title {
  min-width: 120px;
  max-width: 100%;
  font-size: 16px;
  font-weight: 600;
  white-space: nowrap;
  word-break: keep-all;
  overflow: hidden;
  text-overflow: ellipsis;
}

@media (max-width: 1100px) and (min-width: 641px) {
  .config-row {
    grid-template-columns: 92px 84px minmax(0, 1fr);
  }

  .config-actions {
    grid-column: 3;
    justify-content: flex-start;
  }
}

@media (max-width: 640px) {
  .server-config-card :deep(.n-card-header) {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 8px;
  }

  .server-config-card :deep(.n-card-header__main),
  .server-config-card :deep(.n-card-header__extra) {
    width: 100%;
    min-width: 0;
  }

  .server-config-card :deep(.n-card-header__extra) {
    margin-top: 0;
    overflow-x: auto;
    overflow-y: hidden;
  }

  .server-config-actions {
    width: 100%;
    justify-content: flex-start;
  }

  .config-row {
    grid-template-columns: 1fr;
  }

  .config-actions {
    justify-content: flex-start;
  }

  .config-meta {
    gap: 8px;
    flex-direction: column;
  }
}
</style>
