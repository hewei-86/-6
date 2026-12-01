import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import {
  getDevicePosition, hasLocationPermission, locationWasDenied, searchNearby, watchDevicePosition,
  type DevicePoint, type NearbyResult, type NearbyTarget, type SearchRadius,
} from '../services/nearby'
import { distanceMeters, shouldRefreshNearby, type GeoPoint } from '../utils/nearbyLocation'

export function useNearbySearch(isPageVisible: () => boolean, onDevicePoint: (point: DevicePoint) => void) {
  const result = ref<NearbyResult | null>(null)
  const mode = ref<'idle' | 'device' | 'area'>('idle')
  const radius = ref<SearchRadius>(5000)
  const locating = ref(false)
  const searching = ref(false)
  const locationError = ref('')
  const denied = ref(false)
  const searchError = ref('')
  const live = ref(false)
  const documentVisible = ref(true)
  const visible = computed(() => isPageVisible() && documentVisible.value)

  let mounted = false
  let positionVersion = 0
  let searchVersion = 0
  let stopWatch: (() => void) | undefined
  let refreshTimer: ReturnType<typeof setTimeout> | undefined
  let latest: DevicePoint | null = null
  let target: NearbyTarget | null = null
  let lastSearch: (GeoPoint & { requestedAt: number }) | null = null
  let needsPermissionCheck = false

  function stopTracking() {
    positionVersion++
    stopWatch?.()
    stopWatch = undefined
    clearTimeout(refreshTimer)
    refreshTimer = undefined
    live.value = false
    locating.value = false
  }

  function cancelSearch() {
    searchVersion++
    searching.value = false
  }

  async function runSearch(next: NearbyTarget, replace: boolean) {
    if (!visible.value) return
    const currentSearch = ++searchVersion
    target = next
    if (next.kind === 'device') {
      lastSearch = { lng: next.lng, lat: next.lat, requestedAt: Date.now() }
    }
    searching.value = true
    searchError.value = ''
    if (replace) result.value = null
    try {
      const reply = await searchNearby(next, radius.value)
      if (currentSearch === searchVersion) result.value = reply
    } catch (error) {
      if (currentSearch !== searchVersion) return
      result.value = null
      searchError.value = error instanceof Error && 'status' in error && error.status !== 0
        ? error.message
        : '暂时无法查询门店，请检查网络后重试。'
    } finally {
      if (currentSearch === searchVersion) {
        searching.value = false
        queueRefresh()
      }
    }
  }

  function queueRefresh() {
    clearTimeout(refreshTimer)
    refreshTimer = undefined
    if (!visible.value || mode.value !== 'device' || !live.value || !latest || searching.value) return
    const now = Date.now()
    if (shouldRefreshNearby(lastSearch, latest, now)) {
      void runSearch({ kind: 'device', ...latest }, false)
    } else if (lastSearch && distanceMeters(lastSearch, latest) >= 300) {
      refreshTimer = setTimeout(queueRefresh, Math.max(1, lastSearch.requestedAt + 30_000 - now))
    }
  }

  async function locate() {
    if (!visible.value || locating.value) return
    stopTracking()
    cancelSearch()
    const currentPosition = positionVersion
    mode.value = 'device'
    latest = null
    target = null
    radius.value = 5000
    result.value = null
    locationError.value = ''
    searchError.value = ''
    denied.value = false
    locating.value = true
    try {
      const point = await getDevicePosition()
      if (currentPosition !== positionVersion) return
      latest = point
      onDevicePoint(point)
      void runSearch({ kind: 'device', ...point }, true)
      live.value = true
      const unsubscribe = watchDevicePosition((next) => {
        if (currentPosition !== positionVersion) return
        live.value = true
        locationError.value = ''
        latest = next
        onDevicePoint(next)
        queueRefresh()
      }, (error) => {
        if (currentPosition !== positionVersion) return
        live.value = false
        if (error) {
          denied.value = locationWasDenied(error)
          locationError.value = error.message
        }
        if (denied.value || !error) {
          stopTracking()
          if (denied.value) {
            cancelSearch()
            latest = null
            target = null
            result.value = null
          }
        }
      })
      if (currentPosition === positionVersion) stopWatch = unsubscribe
      else unsubscribe()
    } catch (error) {
      if (currentPosition !== positionVersion) return
      denied.value = locationWasDenied(error)
      locationError.value = error instanceof Error ? error.message : '暂时无法获取位置。'
    } finally {
      if (currentPosition === positionVersion) locating.value = false
    }
  }

  function selectArea(area: string) {
    stopTracking()
    mode.value = 'area'
    latest = null
    radius.value = 5000
    locationError.value = ''
    searchError.value = ''
    void runSearch({ kind: 'area', area }, true)
  }

  function refresh(wider = false) {
    if (!target || searching.value) return
    if (wider) radius.value = 10000
    const next = target.kind === 'device' && latest ? { kind: 'device' as const, ...latest } : target
    void runSearch(next, true)
  }

  async function autoLocate() {
    if (needsPermissionCheck) return
    needsPermissionCheck = true
    try {
      if (await hasLocationPermission() && mounted && visible.value && !locating.value && !target && mode.value !== 'area') {
        void locate()
      }
    } finally {
      needsPermissionCheck = false
    }
  }

  function updateDocumentVisibility() {
    // #ifdef H5
    documentVisible.value = document.visibilityState !== 'hidden'
    // #endif
  }

  watch(visible, (shown) => {
    if (!mounted) return
    if (!shown) {
      stopTracking()
      cancelSearch()
      if (mode.value === 'device') {
        latest = null
        target = null
      }
      return
    }
    if (mode.value === 'area') {
      if (target && !result.value && !searchError.value) void runSearch(target, true)
    } else {
      void autoLocate()
    }
  }, { flush: 'sync' })

  onMounted(() => {
    updateDocumentVisibility()
    mounted = true
    // #ifdef H5
    document.addEventListener('visibilitychange', updateDocumentVisibility)
    // #endif
    if (visible.value) void autoLocate()
  })
  onBeforeUnmount(() => {
    mounted = false
    // #ifdef H5
    document.removeEventListener('visibilitychange', updateDocumentVisibility)
    // #endif
    stopTracking()
    cancelSearch()
  })

  return { result, mode, radius, locating, searching, locationError, denied, searchError, live, locate, selectArea, refresh }
}
