import { useEffect, useMemo, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import type { PlayerView, Prompt, PromptOption } from '@battlecon/engine';
import type { ClientMessage, PlayerId, PublicCard, PublicCatalog, RoomView, Session, SetupSelection } from '@battlecon/protocol';
import { clearSession, messageId, readSession, RoomConnection, saveSession } from './transport.js';
import type { ConnectionStatus, PendingChoice } from './transport.js';
import { collectVisibleCards, decisionTitle, eventLabel, optionLabel, otherPlayer, phaseNames, playerName, recommendSelection, statNames, validSelection } from './presentation.js';

type Submit = (message: Exclude<ClientMessage, { type: 'session.attach' }>) => boolean;
type FighterView = PlayerView['players'][string];
const statusLabels: Record<ConnectionStatus, string> = { connecting: '正在连接', online: '已连接', reconnecting: '正在重连', offline: '连接中断', superseded: '已在其他页面连接', expired: '房间已失效' };
const kindNames = { style: '风格', base: '招式', finisher: '终结技' };
const tone = (fighterId: string | null | undefined): string => fighterId?.includes('hikaru') ? 'vermillion' : 'cyan';
function initialSession(): Session | null {
  const session = readSession(window.sessionStorage);
  const invited = new URL(window.location.href).searchParams.get('room')?.toUpperCase();
  return session && (!invited || invited === session.roomId) ? session : null;
}

export function App() {
  const [session, setSession] = useState<Session | null>(initialSession);
  const [view, setView] = useState<RoomView | null>(null);
  const [status, setStatus] = useState<ConnectionStatus>('connecting');
  const [pending, setPending] = useState<PendingChoice | null>(null);
  const [busyRequest, setBusyRequest] = useState<string | null>(null);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const connection = useRef<RoomConnection | null>(null);
  const known = useRef(new Map<string, string>());
  const lastMatch = useRef<string | null>(null);
  useEffect(() => {
    if (!session) return;
    const url = new URL('/ws', window.location.href); url.protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const client = new RoomConnection(session, {
      view(next) {
        if (next.match?.matchId !== lastMatch.current) { known.current.clear(); lastMatch.current = next.match?.matchId ?? null; }
        known.current = collectVisibleCards(next, known.current);
        setView(next);
      },
      status(next) { setStatus(next); if (next !== 'online') setBusyRequest(null); },
      pending: setPending,
      error(message, code) {
        setBusyRequest(null);
        setError(code === 'unknown_room' ? '房间不存在或服务已重新启动。请重新创建房间并邀请对手。'
          : code === 'invalid_session' ? '此座位凭证已失效。请返回大厅重新创建或加入房间。' : message);
      },
      ack(message) { setBusyRequest(current => current === message.requestId ? null : current); },
    }, { url: url.href, storage: window.sessionStorage });
    connection.current = client;
    client.start();
    return () => { client.stop(); connection.current = null; };
  }, [session]);
  function enter(next: Session): void {
    saveSession(window.sessionStorage, next);
    const url = new URL(window.location.href); url.searchParams.set('room', next.roomId); window.history.replaceState(null, '', url);
    setView(null); setError(''); setStatus('connecting'); setSession(next);
  }
  function leave(): void {
    connection.current?.stop(); clearSession(window.sessionStorage, session);
    setSession(null); setView(null); setPending(null); setError(''); setBusyRequest(null);
    const url = new URL(window.location.href); url.searchParams.delete('room'); window.history.replaceState(null, '', url);
  }
  const submit: Submit = message => {
    setError('');
    const sent = connection.current?.send(message) ?? false;
    if (sent && message.type !== 'choice.submit') setBusyRequest(message.requestId);
    return sent;
  };
  const disabled = status !== 'online' || pending !== null || busyRequest !== null;
  async function copyInvite(): Promise<void> {
    const url = new URL(window.location.href); url.search = ''; url.searchParams.set('room', session!.roomId);
    try { await navigator.clipboard.writeText(url.href); setNotice('邀请链接已复制。'); }
    catch { setNotice('请在邀请链接框中选中并复制链接。'); }
  }
  return <div className="app-shell">
    <header className="topbar">
      <div className="brand"><span className="brand-mark" aria-hidden="true">战</span><div><strong>BATTLECON</strong><span>战链 · 双人对战室</span></div></div>
      {session && <div className="connection-tools"><span className={`connection-state ${status}`}><i />{statusLabels[status]}</span>
        {status !== 'online' && status !== 'connecting' && <button className="button ghost small" onClick={() => connection.current?.reconnect()}>{status === 'superseded' ? '在本页重新连接' : '重新连接'}</button>}
        {(status === 'expired' || view?.phase === 'finished') && <button className="button ghost small" onClick={leave}>返回大厅</button>}
      </div>}
    </header>
    <main>
      {error && <div role="alert" className="message error"><span>{error}</span><button onClick={() => setError('')} aria-label="关闭错误提示">×</button></div>}
      {status === 'superseded' && session && <div className="message warning">这个座位已在其他页面打开。自动重连已停止；需要继续时，请在本页重新连接。</div>}
      {notice && <div className="message success" role="status"><span>{notice}</span><button onClick={() => setNotice('')} aria-label="关闭提示">×</button></div>}
      {!session ? <Entry onEnter={enter} onError={setError} /> : <>
        <div className="room-strip"><div><span className="eyebrow">对战房间</span><strong className="room-code">{session.roomId}</strong></div>
          <div className="invite"><input aria-label="邀请链接" readOnly value={`${window.location.origin}/?room=${encodeURIComponent(session.roomId)}`} onFocus={event => event.currentTarget.select()} /><button className="button ghost" onClick={() => void copyInvite()}>复制邀请链接</button></div>
        </div>
        {!view ? <div className="loading-panel"><span className="loading-dot" /><h1>{status === 'expired' ? '请重新建立对战房间' : '正在恢复你的座位'}</h1><p>{status === 'expired' ? '此房间已无法继续连接。返回大厅后可以创建新房间。' : '连接成功后会显示房间和当前选择。'}</p>{status === 'expired' && <button className="button primary" onClick={leave}>返回大厅</button>}</div>
          : view.phase === 'lobby' ? <Lobby view={view} disabled={disabled} submit={submit} />
            : view.match && <Match view={view} known={known.current} disabled={disabled} pending={pending !== null} submit={submit} />}
      </>}
    </main>
    <footer className="page-footer"><span>BattleCON · v4.2 双人对决</span><span>华彩乐段 / 光</span></footer>
  </div>;
}

function Entry({ onEnter, onError }: { onEnter(session: Session): void; onError(message: string): void }) {
  const invited = new URL(window.location.href).searchParams.get('room')?.toUpperCase() ?? '';
  const [mode, setMode] = useState<'create' | 'join'>(invited ? 'join' : 'create');
  const [name, setName] = useState('');
  const [room, setRoom] = useState(invited);
  const [busy, setBusy] = useState(false);
  async function enter(event: FormEvent): Promise<void> {
    event.preventDefault(); if (busy) return;
    setBusy(true); onError('');
    try {
      const path = mode === 'create' ? '/api/rooms' : `/api/rooms/${encodeURIComponent(room.trim().toUpperCase())}/join`;
      const response = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: name.trim() }) });
      const value = await response.json() as Session & { error?: { message?: string }; message?: string };
      if (!response.ok) throw new Error(value.error?.message ?? value.message ?? '暂时无法进入房间，请稍后再试。');
      if (!value.token || !value.roomId || !['p1', 'p2'].includes(value.playerId)) throw new Error('房间信息不完整，请重新尝试。');
      onEnter({ roomId: value.roomId, playerId: value.playerId, token: value.token });
    } catch (error) { onError(error instanceof TypeError ? '无法连接对战服务，请确认服务已启动后重试。' : error instanceof Error ? error.message : '无法进入房间。'); }
    finally { setBusy(false); }
  }
  return <section className="entry-layout">
    <div className="entry-copy"><span className="eyebrow">双人对决</span><h1>建立你的对战房间</h1><p>创建房间，将邀请链接交给对手。双方选好套件并准备后，即可开始对决。</p>
      <div className="entry-fighters"><div className="fighter-emblem cyan"><span>C</span><div><strong>华彩乐段</strong><small>护盾与反击</small></div></div><div className="versus">VS</div><div className="fighter-emblem vermillion"><span>H</span><div><strong>光</strong><small>元素运用</small></div></div></div>
      <div className="entry-note"><p>密选风格与招式</p><p>投入资源，依次结算</p><p>循环牌组，击败对手</p></div>
    </div>
    <form className="entry-form panel" onSubmit={event => void enter(event)}>
      <div className="tab-switch" role="tablist" aria-label="进入方式"><button type="button" role="tab" aria-selected={mode === 'create'} className={mode === 'create' ? 'active' : ''} onClick={() => setMode('create')}>创建房间</button><button type="button" role="tab" aria-selected={mode === 'join'} className={mode === 'join' ? 'active' : ''} onClick={() => setMode('join')}>加入房间</button></div>
      <h2>{mode === 'create' ? '建立你的对战室' : '加入对手的房间'}</h2>
      <label>你的称呼<input autoComplete="nickname" value={name} onChange={event => setName(event.target.value)} placeholder="对手将看到这个名字" required maxLength={24} disabled={busy} /></label>
      {mode === 'join' && <label>房间邀请码<input className="code-input" value={room} onChange={event => setRoom(event.target.value.toUpperCase())} autoCapitalize="characters" placeholder="输入邀请码" required maxLength={12} disabled={busy} /></label>}
      <button className="button primary wide" type="submit" disabled={busy || !name.trim() || mode === 'join' && !room.trim()}>{busy ? '正在进入…' : mode === 'create' ? '创建对战房间' : '加入这个房间'}</button>
      <p className="form-note">座位保存在当前标签页，刷新后可恢复。受邀链接需要点击加入后才会占用座位。</p>
    </form>
  </section>;
}

function Lobby({ view, disabled, submit }: { view: RoomView; disabled: boolean; submit: Submit }) {
  const fighters = Object.values(view.catalog.fighters);
  const [selection, setSelection] = useState<SetupSelection>(() => view.selection ?? recommendSelection(view.catalog, fighters[view.you === 'p1' ? 0 : 1]?.fighterId ?? fighters[0]!.fighterId));
  const own = view.seats[view.you]!;
  const opponent = view.seats[otherPlayer(view.you)];
  const fighter = view.catalog.fighters[selection.fighterId]!;
  const locked = own.ready || disabled;
  useEffect(() => { if (own.ready && view.selection) setSelection(view.selection); }, [own.ready, view.selection]);
  function discard(zone: 'discard1' | 'discard2', index: 0 | 1, value: string): void {
    setSelection(previous => { const pair: [string, string] = [...previous[zone]]; pair[index] = value; return { ...previous, [zone]: pair }; });
  }
  return <section className="lobby">
    <div className="section-heading"><div><span className="eyebrow">开局设置</span><h1>选择你的斗士</h1></div><span className="muted">双方准备后自动开始</span></div>
    <div className="lobby-seats"><div className="seat-line"><span className="seat-indicator self" /><strong>{own.name}</strong><span className="tag">你</span><span className="seat-status">{own.ready ? '已准备' : '选择套件中'}</span></div>
      <div className="seat-line"><span className={`seat-indicator ${opponent?.connected ? 'connected' : ''}`} /><strong>{opponent?.name ?? '等待对手加入'}</strong><span className="seat-status">{opponent ? opponent.ready ? '已准备' : opponent.connected ? '选择套件中' : '暂时离线' : '尚未入座'}</span></div></div>
    <div className="fighter-choices">{fighters.map(item => <button key={item.fighterId} aria-label={`选择斗士：${item.name}`} className={`fighter-choice ${tone(item.fighterId)} ${selection.fighterId === item.fighterId ? 'selected' : ''}`} disabled={locked} aria-pressed={selection.fighterId === item.fighterId} onClick={() => setSelection(recommendSelection(view.catalog, item.fighterId))}>
      <span className="fighter-monogram">{item.englishName[0]}</span><span><strong>{item.name}</strong><small>{item.englishName}</small><p>{item.description}</p></span><span className="selection-indicator" aria-hidden="true">{selection.fighterId === item.fighterId ? '✓' : '+'}</span>
    </button>)}</div>
    <div className="setup-grid"><section className="panel setup-section"><div className="panel-heading"><div><h2>选择终结面</h2><p>开局展示这一面；变招可以发动或翻转它。</p></div></div>
      <div className="finisher-choices">{fighter.finisherIds.map(id => <CardTile key={id} card={view.catalog.cards[id]!} selected={selection.finisher === id} disabled={locked} onSelect={() => setSelection(previous => ({ ...previous, finisher: id }))} color={tone(selection.fighterId)} />)}</div>
    </section><section className="panel setup-section"><div className="panel-heading"><div><h2>设置初始弃牌</h2><p>已预选一组方案，你可以修改。每组一张风格、一张招式。</p></div></div>
      {(['discard1', 'discard2'] as const).map((zone, zoneIndex) => <div className="discard-setting" key={zone}><h3>弃牌堆 {zoneIndex + 1}<span>{zoneIndex === 0 ? '第二次循环时取回' : '第一次循环时取回'}</span></h3><div className="discard-selects">{([0, 1] as const).map(index => <label key={index}>{index === 0 ? '风格' : '招式'}<select value={selection[zone][index]} disabled={locked} onChange={event => discard(zone, index, event.target.value)}>
        {fighter.cardIds.filter(id => view.catalog.cards[id]?.kind === (index === 0 ? 'style' : 'base')).map(id => <option key={id} value={id} disabled={[...selection.discard1, ...selection.discard2].some((selected, selectedIndex) => selected === id && selectedIndex !== zoneIndex * 2 + index)}>{view.catalog.cards[id]!.name}</option>)}
      </select></label>)}</div></div>)}
      <div className="ready-control"><button className={`button ${own.ready ? 'ghost' : 'primary'} wide`} disabled={disabled || !validSelection(view.catalog, selection)} onClick={() => submit(own.ready ? { type: 'room.unready', requestId: messageId('unready') } : { type: 'room.ready', requestId: messageId('ready'), selection })}>{disabled && !own.ready ? '正在确认…' : own.ready ? '取消准备' : '套件已选好，准备对决'}</button><p>{own.ready ? opponent?.ready ? '双方已准备，正在开始对局。' : '等待对手准备。取消准备后可以继续修改。' : '准备后锁定本次选择。'}</p></div>
    </section></div>
  </section>;
}

function CardTile({ card, selected = false, disabled = false, onSelect, color = 'cyan', compact = false }: { card: PublicCard; selected?: boolean; disabled?: boolean; onSelect?(): void; color?: string; compact?: boolean }) {
  const content = <><div className="card-kind"><span>{card.isSwitch ? '变招风格' : kindNames[card.kind]}</span>{selected && <b aria-label="已选择">✓</b>}</div><h3>{card.name}</h3><p className="card-english">{card.englishName}</p><dl className="card-stats">{(['range', 'power', 'priority', 'guard'] as const).map(stat => <div key={stat}><dt>{{ range: '距离', power: '威力', priority: '速度', guard: '韧性' }[stat]}</dt><dd>{card.stats[stat]}</dd></div>)}</dl>{card.keywords.length > 0 && <div className="card-keywords">{card.keywords.map((keyword, index) => <span key={index}>{keyword}</span>)}</div>}</>;
  return <article className={`game-card ${card.kind} ${color} ${selected ? 'selected' : ''} ${compact ? 'compact' : ''}`}>
    {onSelect ? <button className="card-main" disabled={disabled} aria-label={`选择${kindNames[card.kind]}：${card.name}`} aria-pressed={selected} onClick={onSelect}>{content}</button> : <div className="card-main">{content}</div>}
    <details className="card-details"><summary>卡牌详情</summary><div>{card.effects.length ? card.effects.map((text, index) => <p key={index}>{text}</p>) : <p>无额外触发效果。</p>}</div></details>
  </article>;
}

function Match({ view, known, disabled, pending, submit }: { view: RoomView; known: ReadonlyMap<string, string>; disabled: boolean; pending: boolean; submit: Submit }) {
  const match = view.match!;
  const own = match.players[view.you]!;
  const opponentId = otherPlayer(view.you);
  const prompt = match.prompts[0];
  const [confirmResign, setConfirmResign] = useState(false);
  const waiting = prompt ? decisionTitle(prompt) : own.locked && ['setup', 'clash'].includes(match.phase) ? `已锁定，等待${playerName(view, opponentId)}` : `等待${playerName(view, opponentId)}选择`;
  const log = useMemo(() => match.events.map(event => ({ event, label: eventLabel(event, view, known) })).filter(item => item.label).slice(-60).reverse(), [match.events, view, known]);
  function choose(option: PromptOption): void {
    if (!prompt) return;
    submit({ type: 'choice.submit', requestId: messageId('choice'), commandId: messageId('command'), promptId: prompt.promptId, answer: option.id });
  }
  return <section className="match-screen">
    <div className="match-meta"><span className="beat-number">第 <strong>{match.beat}</strong> 回合</span><span className="phase-tag">{phaseNames[match.phase]}</span><span className="pool-label">公共能量 <b>{match.energyPool}</b></span>{match.finalBeat && <span className="tag danger">最终回合</span>}
      {view.phase === 'playing' && <button className="text-button resign-button" onClick={() => setConfirmResign(true)} disabled={disabled}>认输</button>}</div>
    {view.phase === 'finished' && <div className="result-panel" role="status"><span className="eyebrow">对局结束</span><h1>{match.winner === view.you ? '你赢得了这场对决' : `${playerName(view, match.winner)}获胜`}</h1><p>结算记录与公开牌区仍可查看。</p></div>}
    <div className="fighter-huds">{[view.you, opponentId].map(player => <FighterHud key={player} player={player} view={view} />)}</div>
    <div className="battlefield panel" aria-label="七格战场"><div className="battlefield-caption"><span>{view.catalog.fighters[own.fighterId ?? '']?.name}</span><span>七格战场</span><span>{view.catalog.fighters[match.players[opponentId]!.fighterId ?? '']?.name}</span></div><div className="board-track">{Array.from({ length: 7 }, (_, index) => <div className="board-space" key={index} aria-label={`第${index + 1}格`}><span className="space-number">{index + 1}</span>{(['p1', 'p2'] as const).filter(player => match.players[player]!.position === index + 1).map(player => <div className={`fighter-piece ${tone(match.players[player]!.fighterId)}`} key={player}><strong>{view.catalog.fighters[match.players[player]!.fighterId ?? '']?.englishName[0] ?? '·'}</strong><span>{player === view.you ? '你' : '对手'}</span></div>)}<span className="space-anchor" /></div>)}</div></div>
    <div className="attack-previews">{[view.you, opponentId].map(player => <AttackPreview key={player} view={view} player={player} />)}</div>
    <div className="match-body"><div className="decision-column">
      {view.phase === 'playing' && <section className="decision-panel panel" aria-labelledby="decision-title"><div className="decision-heading"><span className={`decision-light ${prompt ? 'active' : ''}`} /><div><span className="eyebrow">{pending ? '正在确认你的选择' : prompt ? '轮到你选择' : '对手正在思考'}</span><h2 id="decision-title">{pending ? '已发送，等待裁定' : waiting}</h2></div></div>
        {prompt?.kind === 'attack' ? <AttackChooser key={prompt.promptId} prompt={prompt} own={own} view={view} disabled={disabled} onChoose={choose} />
          : prompt ? <div className={`prompt-options ${prompt.kind}`}>{prompt.options.map(option => {
            const data = option.data !== null && typeof option.data === 'object' && !Array.isArray(option.data) ? option.data : {};
            const defId = typeof data.base === 'string' ? known.get(data.base) : undefined;
            const card = defId ? view.catalog.cards[defId] : undefined;
            return card ? <CardTile key={option.id} card={card} color={tone(own.fighterId)} disabled={disabled} onSelect={() => choose(option)} />
              : <button className={`button option-button ${option.id === 'pass' || option.id.startsWith('skip:') ? 'ghost' : ''}`} key={option.id} disabled={disabled} onClick={() => choose(option)}>{optionLabel(prompt, option, view, known)}</button>;
          })}</div> : <p className="waiting-note">对手完成选择后，对局会自动继续。</p>}
      </section>}
      {(!prompt || prompt.kind !== 'attack') && <details className="panel hand-reference"><summary>你的手牌 <span>{own.handCount} 张</span></summary><div className="reference-cards">{(own.hand ?? []).map(card => <CardTile key={card.instanceId} card={view.catalog.cards[card.defId]!} color={tone(own.fighterId)} compact />)}</div></details>}
      <div className="zones-grid">{[view.you, opponentId].map(player => <PlayerZones key={player} view={view} player={player} />)}</div>
      <details className="panel public-reference"><summary>双方公开参考套件 <span>查看所有卡牌与终结技</span></summary><div className="reference-seats">{[view.you, opponentId].map(player => { const p = match.players[player]!; const fighter = view.catalog.fighters[p.fighterId ?? '']; return fighter && <section key={player}><h3>{playerName(view, player)} · {fighter.name}</h3><div className="reference-cards">{[...fighter.cardIds, ...fighter.finisherIds].map(id => <CardTile key={id} card={view.catalog.cards[id]!} color={tone(fighter.fighterId)} compact />)}</div></section>; })}</div></details>
    </div><aside className="panel event-panel"><div className="panel-heading"><h2>结算记录</h2><span className="muted">最近 60 条</span></div><ol className="event-log">{log.map(({ event, label }) => <li key={event.seq}><span className="event-beat">{event.beat}</span><p>{label}</p></li>)}</ol></aside></div>
    {confirmResign && <div className="modal-backdrop"><section className="confirm-dialog panel" role="alertdialog" aria-modal="true" aria-labelledby="resign-title"><span className="eyebrow">结束本场对决</span><h2 id="resign-title">确认认输？</h2><p>认输后，本场对决结束，对手获胜。</p><div><button className="button ghost" autoFocus onClick={() => setConfirmResign(false)}>继续对决</button><button className="button danger-button" onClick={() => { setConfirmResign(false); submit({ type: 'match.resign', requestId: messageId('resign') }); }}>确认认输</button></div></section></div>}
  </section>;
}

function FighterHud({ player, view }: { player: PlayerId; view: RoomView }) {
  const match = view.match!;
  const p = match.players[player]!;
  const fighter = view.catalog.fighters[p.fighterId ?? ''];
  const ids = [...new Set(p.components.map(component => component.componentId))];
  return <section className={`fighter-hud ${tone(p.fighterId)}`}><div className="hud-heading"><span className="hud-monogram">{fighter?.englishName[0]}</span><div><span className="hud-player">{playerName(view, player)}<span className="tag">{player === view.you ? '你' : '对手'}</span></span><h2>{fighter?.name ?? '斗士'}</h2></div><span className={`initiative ${match.initiative === player ? 'first' : ''}`}>{match.initiative === player ? '先手' : '后手'}</span></div>
    <div className="hud-numbers"><div className="life"><span>生命</span><strong>{p.life}</strong><small>/ 20</small></div><div className="energy"><span>能量</span><strong>{p.resource}</strong><small>◈</small></div><div className="hand-count"><span>手牌</span><strong>{p.handCount}</strong><small>张</small></div></div>
    <div className="component-row">{ids.map(id => { const group = p.components.filter(component => component.componentId === id); const available = group.filter(component => component.zone === 'supply').length; return <span className={`component-chip ${available ? '' : 'depleted'}`} key={id} title={view.catalog.components[id]?.description}>{view.catalog.components[id]?.name ?? '配件'}<b>{available}{group.length > 1 ? `/${group.length}` : ''}</b></span>; })}</div>
    <div className="status-row">{p.stunned && <span className="status-chip negative">眩晕</span>}{p.bonuses.map(bonus => <span className="status-chip" key={bonus.bonusId}>{bonus.starts > match.beat ? '下回合 ' : ''}{statNames[bonus.stat] ?? '状态'}{!['avoid', 'stunImmune'].includes(bonus.stat) ? ` ${bonus.amount >= 0 ? '+' : ''}${bonus.amount}` : ''}</span>)}{p.finisher && <span className="finisher-label">终结面：{view.catalog.cards[p.finisher.defId]?.name}{p.finisher.used ? ' · 已使用' : ''}</span>}</div>
  </section>;
}

function AttackPreview({ view, player }: { view: RoomView; player: PlayerId }) {
  const p = view.match!.players[player]!;
  const attack = p.attack;
  const names = attack ? (attack.finisher ? [attack.finisher] : [attack.style, attack.base]).map(card => view.catalog.cards[card.defId]?.name ?? '卡牌').join(' · ') : null;
  return <div className={`attack-preview ${tone(p.fighterId)}`}><span>{player === view.you ? '你的攻击' : '对手的攻击'}</span><strong>{names ?? (p.locked ? '已锁定，尚未展示' : '尚未选定')}</strong>{attack && <details><summary>查看卡面</summary><div className="reference-cards">{(attack.finisher ? [attack.finisher] : [attack.style, attack.base]).map(card => <CardTile key={card.instanceId} card={view.catalog.cards[card.defId]!} color={tone(p.fighterId)} compact />)}</div></details>}</div>;
}

function AttackChooser({ prompt, own, view, disabled, onChoose }: { prompt: Prompt; own: FighterView; view: RoomView; disabled: boolean; onChoose(option: PromptOption): void }) {
  const [style, setStyle] = useState('');
  const [base, setBase] = useState('');
  const option = prompt.options.find(item => { const data = item.data as { style: string; base: string }; return data.style === style && data.base === base; });
  const hand = own.hand ?? [];
  return <div className="attack-chooser"><p className="choice-help">分别选一张风格和招式，再锁定组合。双方展示前，对手看不到你的选择。</p><div className="hand-columns">{(['style', 'base'] as const).map(kind => <section key={kind}><h3>{kind === 'style' ? '选择风格' : '选择招式'}<span>{kind === 'style' ? style ? '已选 1 张' : '待选择' : base ? '已选 1 张' : '待选择'}</span></h3><div className="hand-cards">{hand.filter(card => view.catalog.cards[card.defId]?.kind === kind).map(card => <CardTile key={card.instanceId} card={view.catalog.cards[card.defId]!} color={tone(own.fighterId)} selected={(kind === 'style' ? style : base) === card.instanceId} disabled={disabled} onSelect={() => (kind === 'style' ? setStyle : setBase)(card.instanceId)} />)}</div></section>)}</div>
    <div className="lock-combination"><div><span>本回合组合</span><strong>{view.catalog.cards[hand.find(card => card.instanceId === style)?.defId ?? '']?.name ?? '未选风格'}<i>＋</i>{view.catalog.cards[hand.find(card => card.instanceId === base)?.defId ?? '']?.name ?? '未选招式'}</strong></div><button className="button primary" disabled={disabled || !option} onClick={() => option && onChoose(option)}>锁定攻击组合</button></div>
  </div>;
}

function PlayerZones({ view, player }: { view: RoomView; player: PlayerId }) {
  const p = view.match!.players[player]!;
  return <section className="panel player-zones"><h3>{playerName(view, player)}的牌区</h3>{(['discard1', 'discard2'] as const).map((zone, index) => <details key={zone}><summary>弃牌堆 {index + 1}<span>{p[zone].length} 张</span></summary><div className="zone-cards">{p[zone].length ? p[zone].map(card => <CardTile key={card.instanceId} card={view.catalog.cards[card.defId]!} color={tone(p.fighterId)} compact />) : <p className="muted">当前为空</p>}</div></details>)}{p.removed.length > 0 && <details><summary>已移出游戏<span>{p.removed.length} 张</span></summary><div className="zone-cards">{p.removed.map(card => <CardTile key={card.instanceId} card={view.catalog.cards[card.defId]!} color={tone(p.fighterId)} compact />)}</div></details>}</section>;
}
