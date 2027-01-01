export const header = (message, name) => message.payload?.headers?.find(h => h.name.toLowerCase() === name.toLowerCase())?.value || '';
export const when = message => Number(message.internalDate);
export const has = (message, label) => (message.labelIds || []).includes(label);
export const isMine = message => has(message, 'SENT') && !has(message, 'DRAFT');  // Gmail sets SENT itself. A sender can be forged

export function addresses(line) {
  return (line.match(/(?:"(?:\\.|[^"\\])*"|[^,"])+/g) || []).map(entry => {
    const [, name, address] = entry.match(/^(.*)<([^<>]*)>\s*$/s) || [null, '', entry];
    return {name: name.trim().replace(/^"|"$/g, '').replace(/\\(.)/g, '$1'), address: address.trim().toLowerCase()};
  }).filter(({address}) => /^[\w.+'-]+@[\w.-]+$/.test(address));
}
export const listed = (message, ...names) => names.flatMap(name => addresses(header(message, name)).map(a => a.address));

// You sent it, and to them, after they wrote. A copy (Cc) is not an answer
export const answered = (message, address, since) => isMine(message) && when(message) > since && listed(message, 'To').includes(address);

export const detuning = days => days < 7 ? 0 : days < 30 ? 25 : days < 90 ? 50 : 90;

export function sweater(days, letters, seat) {
  return {motif: 'envelope', bulbs: Math.floor(days / 7), threads: letters - 1, pattern: seat, colours: (seat * 2 + 1) % 6,
    fit: days < 30 ? 'too big' : days < 90 ? 'worn' : 'unravelling'};
}
