const monthNames = [
  "Jan",
  "Feb",
  "Mar",
  "Apr",
  "May",
  "Jun",
  "Jul",
  "Aug",
  "Sep",
  "Oct",
  "Nov",
  "Dec"
];

const utcDateTimeFormatter = new Intl.DateTimeFormat("en-US", {
  day: "numeric",
  hour: "numeric",
  hour12: true,
  minute: "2-digit",
  month: "short",
  timeZone: "UTC",
  timeZoneName: "short",
  year: "numeric"
});

export function date(value) {
  const [year, month, day] = String(value).split("-").map(Number);
  return `${monthNames[month - 1]} ${day}, ${year}`;
}

export function dateTime(value) {
  return utcDateTimeFormatter.format(new Date(value));
}

export function period([year, quarter]) {
  return `Q${quarter} ${year}`;
}
