interface Props {
  className?: string
  /** Use the detailed logo (landing page hero). Otherwise the simple mark, which stays clear at small sizes. */
  large?: boolean
}

/** The QuillVerge AI logo: a research paper inside a network of connected fields. */
export function Logo({ className = 'h-8 w-8', large = false }: Props) {
  return (
    <img
      src={large ? '/logo-256.webp' : '/logo-mark.svg'}
      alt=""
      aria-hidden="true"
      width={large ? 256 : 64}
      height={large ? 256 : 64}
      className={`object-contain ${className}`}
    />
  )
}
