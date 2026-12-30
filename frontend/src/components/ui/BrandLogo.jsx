export default function BrandLogo({ showWordmark = false, size = 38 }) {
  return (
    <div className="flex shrink-0 items-center gap-2.5" title="EduFin Assist">
      <svg
        width={size}
        height={size}
        viewBox="0 0 48 48"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="block shrink-0"
        aria-hidden="true"
      >
        <rect width="48" height="48" rx="12" fill="#171719" />
        <rect
          x="0.75"
          y="0.75"
          width="46.5"
          height="46.5"
          rx="11.25"
          stroke="#ffffff"
          strokeOpacity="0.1"
          strokeWidth="1.5"
        />
        <path d="M24 11L39 18.5L24 26L9 18.5L24 11Z" fill="#F4F4F5" />
        <path
          d="M15 24.75L24 29.25L33 24.75V30.25C33 32.1 29 35 24 35C19 35 15 32.1 15 30.25V24.75Z"
          fill="#A1A1AA"
        />
        <path
          d="M36.5 19.75V28"
          stroke="#C23B3B"
          strokeWidth="2.4"
          strokeLinecap="round"
        />
        <circle cx="36.5" cy="30" r="2.4" fill="#C23B3B" />
      </svg>

      {showWordmark && (
        <div className="min-w-0 leading-tight">
          <p className="truncate text-sm font-semibold tracking-tight text-slate-900">
            EduFin <span className="font-normal text-slate-500">Assist</span>
          </p>
          <p className="truncate text-[10px] font-medium text-slate-400">
            Education &amp; Finance
          </p>
        </div>
      )}
    </div>
  );
}
