import { useEffect, useRef, type RefObject } from 'react'

interface GsiCredentialResponse {
  credential: string
}

declare global {
  interface Window {
    google?: {
      accounts: {
        id: {
          initialize: (config: {
            client_id: string
            callback: (response: GsiCredentialResponse) => void
          }) => void
          renderButton: (
            parent: HTMLElement,
            options: {
              theme?: string
              size?: string
              text?: string
              shape?: string
              width?: number
            },
          ) => void
        }
      }
    }
  }
}

const GSI_URL = 'https://accounts.google.com/gsi/client'

export function useGoogleSignIn(
  clientId: string,
  containerRef: RefObject<HTMLDivElement | null>,
  onCredential: (credential: string) => void,
) {
  const callbackRef = useRef(onCredential)
  callbackRef.current = onCredential

  useEffect(() => {
    if (!clientId) return

    const mount = () => {
      if (!window.google) return
      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: (res) => callbackRef.current(res.credential),
      })
      const el = containerRef.current
      if (el) {
        window.google.accounts.id.renderButton(el, {
          theme: 'filled_black',
          size: 'large',
          text: 'signin_with',
          shape: 'rectangular',
          width: 328,
        })
      }
    }

    if (window.google) {
      mount()
      return
    }

    const existing = document.querySelector<HTMLScriptElement>(
      `script[src="${GSI_URL}"]`,
    )
    if (existing) {
      existing.addEventListener('load', mount, { once: true })
      return () => existing.removeEventListener('load', mount)
    }

    const script = document.createElement('script')
    script.src = GSI_URL
    script.async = true
    script.defer = true
    script.addEventListener('load', mount, { once: true })
    document.head.appendChild(script)
  }, [clientId, containerRef])
}
