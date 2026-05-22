type MetricItemProps = {
  label: string;
  value: string;
  description: string;
};

export default function MetricItem({ label, value, description }: MetricItemProps) {
  return (
    <article className="metric-item">
      <span>{label}</span>
      <strong>{value}</strong>
      <p>{description}</p>
    </article>
  );
}
