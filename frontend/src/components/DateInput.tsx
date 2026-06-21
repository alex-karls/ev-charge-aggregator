import { useEffect, useState } from 'react'

interface Props {
  value: string
  onChange: (iso: string) => void
  className?: string
  style?: React.CSSProperties
}

function isoToDisplay(iso: string): string {
  if (!iso || iso.length < 10) return ''
  const [y, m, d] = iso.slice(0, 10).split('-')
  return `${d}/${m}/${y}`
}

function displayToIso(display: string): string | null {
  const match = display.match(/^(\d{2})\/(\d{2})\/(\d{4})$/)
  if (!match) return null
  const [, d, m, y] = match
  return `${y}-${m}-${d}`
}

export default function DateInput({ value, onChange, className, style }: Props) {
  const [display, setDisplay] = useState(() => isoToDisplay(value))

  useEffect(() => {
    setDisplay(isoToDisplay(value))
  }, [value])

  return (
    <input
      type="text"
      className={className}
      style={style}
      placeholder="DD/MM/YYYY"
      maxLength={10}
      value={display}
      onChange={(e) => {
        const raw = e.target.value
        setDisplay(raw)
        const iso = displayToIso(raw)
        if (iso) onChange(iso)
      }}
    />
  )
}
