interface Props {
  className?: string
  /** Use the larger image (for the landing page hero). */
  large?: boolean
}

/** The QuillVerge AI logo: a research paper inside a network of connected fields. */
export function Logo({ className = 'h-8 w-8', large = false }: Props) {
  return (
    <img
      src={large ? '/logo-256.webp' : '/logo-128.png'}
      alt=""
      aria-hidden="true"
      width={large ? 256 : 128}
      height={large ? 256 : 128}
      className={`object-contain ${className}`}
    />
  )
}
