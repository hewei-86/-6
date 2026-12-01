import { getAuthToken } from '../services/api'

export interface DownloadOptions {
  url: string
  /** 文件名（不含扩展名会被自动补 .jpg） */
  filename?: string
  /** 小程序保存失败时提示的兜底文案 */
  onFallback?: () => void
}

function authHeader(): Record<string, string> {
  const token = getAuthToken()
  return token ? { Authorization: `Bearer ${token}` } : {}
}

function safeName(name?: string): string {
  const base = (name || `jiayu-${Date.now()}`).replace(/[\\/:*?"<>|\s]+/g, '-')
  return /\.[a-z0-9]{2,4}$/i.test(base) ? base : `${base}.jpg`
}

/**
 * 保存图片：H5 走 blob 下载（微信内置浏览器直接开直链会白屏），
 * 小程序 / App 先 downloadFile 再存相册。
 */
export async function saveImageToDevice(options: DownloadOptions): Promise<void> {
  const filename = safeName(options.filename)

  // #ifdef H5
  const response = await fetch(options.url, { headers: authHeader() })
  if (!response.ok) throw new Error(`下载失败（${response.status}）`)
  const blob = await response.blob()
  const objectUrl = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = objectUrl
  link.download = filename
  link.style.display = 'none'
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  setTimeout(() => URL.revokeObjectURL(objectUrl), 4000)
  // #endif

  // #ifndef H5
  await new Promise<void>((resolve, reject) => {
    uni.downloadFile({
      url: options.url,
      header: authHeader(),
      success: (result) => {
        if (result.statusCode !== 200) {
          reject(new Error(`下载失败（${result.statusCode}）`))
          return
        }
        uni.saveImageToPhotosAlbum({
          filePath: result.tempFilePath,
          success: () => resolve(),
          fail: (error) => {
            const message = String((error as { errMsg?: string })?.errMsg || '')
            if (message.includes('auth') || message.includes('authorize')) {
              uni.showModal({
                title: '需要相册权限',
                content: '保存图片需要访问相册，去设置里打开权限后再试一次。',
                confirmText: '去设置',
                success: (modal) => {
                  if (modal.confirm) uni.openSetting({})
                },
              })
            }
            reject(new Error(message || '保存到相册失败'))
          },
        })
      },
      fail: (error) => {
        options.onFallback?.()
        reject(new Error(error.errMsg || '下载失败'))
      },
    })
  })
  // #endif
}

/** 复制图片链接（H5 桌面浏览器保存不便时的兜底） */
export function copyImageLink(url: string): Promise<void> {
  return new Promise((resolve, reject) => {
    uni.setClipboardData({
      data: url,
      success: () => resolve(),
      fail: () => reject(new Error('复制失败')),
    })
  })
}
