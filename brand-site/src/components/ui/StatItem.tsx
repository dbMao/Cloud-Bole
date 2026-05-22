type StatItemProps = {
  label: string;
  value: string;
  description: string;
};

export default function StatItem({ label, value, description }: StatItemProps) {
  return (
    <article className="stat-item">
      <span>{label}</span>
      <strong>{value}</strong>
      <p>{description}</p>
    </article>
  );
}
