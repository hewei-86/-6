import { apiRequest } from './api'
import type { GeoPoint } from '../utils/nearbyLocation'

export interface DevicePoint extends GeoPoint {
  coord_type: 'wgs84' | 'gcj02'
}

export type NearbyTarget = ({ kind: 'device' } & DevicePoint) | { kind: 'area'; area: string }
export type SearchRadius = 5000 | 10000

export interface NearbySalon extends GeoPoint {
  id: string
  name: string
  area: string
  address: string
  distance: number
  tel: string | null
  rating: number | null
  price: number | null
}

export interface NearbyResult {
  center: GeoPoint & { label: string }
  radius: SearchRadius
  salons: NearbySalon[]
}

export function searchNearby(target: NearbyTarget, radius: SearchRadius): Promise<NearbyResult> {
  return apiRequest('/nearby/salons', { auth: false, method: 'POST', data: { ...target, radius } })
}

class DeviceLocationError extends Error {
  constructor(message: string, readonly denied = false) {
    super(message)
  }
}

function positionError(denied: boolean, timeout = false) {
  if (denied) return new DeviceLocationError('定位权限未开启，可在设置中授权或手动选择区域。', true)
  return new DeviceLocationError(timeout ? '定位超时，请重新定位或手动选择区域。' : '暂时无法获取位置，请检查设备的位置服务。')
}

export async function hasLocationPermission(): Promise<boolean> {
  // #ifdef H5
  try {
    return (await navigator.permissions.query({ name: 'geolocation' })).state === 'granted'
  } catch {
    return false
  }
  // #endif
  // #ifdef MP-WEIXIN
  return new Promise((resolve) => uni.getSetting({
    success: (result) => resolve(result.authSetting['scope.userLocation'] === true),
    fail: () => resolve(false),
  }))
  // #endif
  // #ifndef H5 || MP-WEIXIN
  return false
  // #endif
}

export function getDevicePosition(): Promise<DevicePoint> {
  return new Promise((resolve, reject) => {
    // #ifdef H5
    if (!window.isSecureContext || !navigator.geolocation) {
      reject(new DeviceLocationError('网页定位需要 HTTPS 或本机 localhost，也可以手动选择区域。'))
      return
    }
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => resolve({ lng: coords.longitude, lat: coords.latitude, coord_type: 'wgs84' }),
      (error) => reject(positionError(error.code === 1, error.code === 3)),
      { enableHighAccuracy: true, timeout: 10_000, maximumAge: 0 },
    )
    // #endif
    // #ifndef H5
    const coord_type = 'gcj02'
    uni.getLocation({
      type: coord_type,
      isHighAccuracy: true,
      highAccuracyExpireTime: 4000,
      success: ({ longitude, latitude }) => resolve({ lng: longitude, lat: latitude, coord_type }),
      fail: (error) => reject(positionError(/deny|denied|permission|auth|拒绝/i.test(error.errMsg), /timeout|超时/i.test(error.errMsg))),
    })
    // #endif
  })
}

export function locationWasDenied(error: unknown): boolean {
  return error instanceof DeviceLocationError && error.denied
}

export function watchDevicePosition(
  onPosition: (point: DevicePoint) => void,
  onError: (error?: Error) => void,
): () => void {
  // #ifdef H5
  const id = navigator.geolocation.watchPosition(
    ({ coords }) => onPosition({ lng: coords.longitude, lat: coords.latitude, coord_type: 'wgs84' }),
    (error) => onError(positionError(error.code === 1, error.code === 3)),
    { enableHighAccuracy: true, maximumAge: 5000, timeout: 20_000 },
  )
  return () => navigator.geolocation.clearWatch(id)
  // #endif
  // #ifdef MP-WEIXIN
  if (typeof uni.startLocationUpdate !== 'function' || typeof uni.onLocationChange !== 'function') {
    onError()
    return () => {}
  }
  const coord_type = 'gcj02'
  let active = true
  const listener = ({ longitude, latitude }: { longitude?: number; latitude?: number }) => {
    if (active && typeof longitude === 'number' && typeof latitude === 'number') {
      onPosition({ lng: longitude, lat: latitude, coord_type })
    }
  }
  uni.onLocationChange(listener)
  uni.startLocationUpdate({
    type: coord_type,
    success: () => { if (!active) uni.stopLocationUpdate() },
    fail: () => { if (active) onError() },
  })
  return () => {
    active = false
    uni.offLocationChange(listener)
    uni.stopLocationUpdate()
  }
  // #endif
  // #ifndef H5 || MP-WEIXIN
  return () => {}
  // #endif
}
