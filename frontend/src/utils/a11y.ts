export function getAriaStatusLabel(online: boolean, name: string): string {
  return `${name} is ${online ? 'online' : 'offline'}`;
}
