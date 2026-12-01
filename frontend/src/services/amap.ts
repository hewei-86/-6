import type { GeoPoint } from '../utils/nearbyLocation'

declare global {
  interface Window {
    AMap?: any
    _AMapSecurityConfig?: { securityJsCode: string }
  }
}

let sdkPromise: Promise<any> | undefined

export function loadAmapSdk(): Promise<any> {
  const key = import.meta.env.VITE_AMAP_KEY
  if (!key) return Promise.reject(new Error('网页地图未配置'))
  if (window.AMap) return Promise.resolve(window.AMap)
  if (!sdkPromise) {
    const securityCode = import.meta.env.VITE_AMAP_SECURITY_CODE
    if (securityCode) window._AMapSecurityConfig = { securityJsCode: securityCode }

    sdkPromise = new Promise((resolve, reject) => {
      const script = document.createElement('script')
      script.src = `https://webapi.amap.com/maps?v=2.0&key=${encodeURIComponent(key)}`
      script.async = true
      const fail = () => {
        clearTimeout(timeout)
        script.remove()
        reject(new Error('高德地图加载失败'))
      }
      const timeout = setTimeout(fail, 10_000)
      script.onerror = fail
      script.onload = () => {
        clearTimeout(timeout)
        if (window.AMap) resolve(window.AMap)
        else fail()
      }
      document.head.appendChild(script)
    }).catch((error) => {
      sdkPromise = undefined
      throw error
    })
  }
  return sdkPromise
}

export function convertBrowserPoint(AMap: any, point: GeoPoint): Promise<GeoPoint | null> {
  return new Promise((resolve) => {
    const timeout = setTimeout(() => resolve(null), 5000)
    AMap.convertFrom([point.lng, point.lat], 'gps', (status: string, result: any) => {
      clearTimeout(timeout)
      const converted = result?.locations?.[0]
      if (status === 'complete' && Number.isFinite(converted?.lng) && Number.isFinite(converted?.lat)) {
        resolve({ lng: converted.lng, lat: converted.lat })
      } else {
        resolve(null)
      }
    })
  })
}
