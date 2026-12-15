// Dados iniciais: cardápio DEMONSTRATIVO montado a partir do Instagram (@onigiridailhagja, dez/2026),
// cupom ALOHA, bairros do Guarujá e o primeiro usuário (dono). Idempotente: só roda se não houver categorias.
// Sabores e preços vêm da arte "Cardápio" do Patrick (15/12): R$ 16,50; Shimeji R$ 13,90; sabores especiais (fresco) R$ 17,90.
// Fotos: as reais do Patrick com prato e fundo trocados no Higgsfield (o onigiri é o da foto; todas são do de salmão).
// Combos, caixas, kits de evento, taxas e o cupom são PROPOSTA: validar com o Patrick antes de ir ao ar.
import { agora, hashSenha, uid } from './util.js';

const F = '/assets/fotos/';
const ACOMP = [{ nome: 'Acompanha', minimo: 1, maximo: 1, opcoes: ['Cream cheese', 'Maionese'] }];
const SABORES = ['Salmão', 'Atum', 'Atum spicy', 'Salmão crispy', 'Shimeji'];
const CARDAPIO = [
  { nome: 'Onigiris', descricao: 'Feitos no dia, alga crocante e 30 g de proteína em cada unidade.', itens: [
    { n: 'Onigiri de Salmão', d: 'Salmão com cream cheese ou maionese.', p: 16.5, f: 'salmao-quadrado.webp', tag: 'Mais pedido', destaque: 1, grupos: ACOMP },
    { n: 'Onigiri de Atum', d: 'Atum com cream cheese ou maionese.', p: 16.5, f: 'salmao-prato-sol.webp', grupos: ACOMP },
    { n: 'Onigiri Atum Spicy', d: 'Atum levemente apimentado.', p: 16.5, f: 'salmao-hibisco.webp', tag: 'Picante' },
    { n: 'Onigiri Salmão Crispy', d: 'Salmão com Doritos: crocante por dentro e por fora.', p: 16.5, f: 'nori-areia.webp', tag: 'Crocante' },
    { n: 'Onigiri Shimeji', d: 'Cogumelo shimeji: a opção vegetariana.', p: 13.9, tag: 'Vegetariano' },
    { n: 'Onigiri Salmão Fresco', d: 'Sabor especial: salmão fresco com cream cheese ou maionese.', p: 17.9, tag: 'Sabor especial', grupos: ACOMP },
    { n: 'Onigiri Atum Fresco', d: 'Sabor especial: atum fresco com cream cheese ou maionese.', p: 17.9, tag: 'Sabor especial', grupos: ACOMP }] },
  { nome: 'Combos', descricao: 'Pra dividir (ou não).', itens: [
    { n: 'Combo Duo', d: 'Dois onigiris. Escolha até 2 sabores; sem escolha, vai sortido.', p: 30, f: 'embalagem-sol.webp', tag: 'Pra dois',
      grupos: [{ nome: 'Sabores do combo', minimo: 0, maximo: 2, opcoes: SABORES }] },
    { n: 'Combo Treino', d: 'Três onigiris: 90 g de proteína pra fechar o dia.', p: 42, f: 'embalagem-mar.webp', tag: '90 g de proteína',
      grupos: [{ nome: 'Sabores do combo', minimo: 0, maximo: 3, opcoes: SABORES }] }] },
  { nome: 'Caixas para compartilhar', descricao: 'Para a família, a galera ou o escritório.', itens: [
    { n: 'Caixa sortida', d: 'Onigiris embalados um a um, nos sabores que você escolher.', p: 85, f: 'embalagem-mar.webp', variacoes: [['6 unidades', 85], ['12 unidades', 160]],
      grupos: [{ nome: 'Sabores', minimo: 1, maximo: 5, opcoes: SABORES }] }] },
  { nome: 'Encomendas: eventos e empresas', descricao: 'Pedido com 24 h de antecedência. Para mais de 100 unidades, peça um orçamento.', itens: [
    { n: 'Kit Festa · 25 unidades', d: 'Aniversário, reunião, confraternização. Embalados um a um, com etiqueta. Informe data e horário na observação.', p: 325, f: 'embalagem-sol.webp',
      grupos: [{ nome: 'Sabores', minimo: 1, maximo: 5, opcoes: SABORES }] },
    { n: 'Kit Evento · 50 unidades', d: 'Coffee break, workshop, evento de academia. Informe data e horário na observação.', p: 600, f: 'embalagem-mar.webp',
      grupos: [{ nome: 'Sabores', minimo: 1, maximo: 5, opcoes: SABORES }] },
    { n: 'Kit Corporativo · 100 unidades', d: 'Para empresas e grandes eventos, com entrega agendada. Informe data e horário na observação.', p: 1150, f: 'onigiri-embalagem.webp', tag: 'Melhor preço por unidade',
      grupos: [{ nome: 'Sabores', minimo: 1, maximo: 5, opcoes: SABORES }] }] },
];

const BAIRROS = [['Enseada', 5], ['Pitangueiras', 6], ['Astúrias', 6], ['Tombo', 7], ['Guaiúba', 8], ['Jardim Virgínia', 6], ['Vila Alice', 7], ['Santa Rosa', 7], ['Pae Cará', 9], ['Vicente de Carvalho', 10], ['Perequê', 10]];

export async function seed(db, dono) {
  const ops = [];
  const t = agora();
  if (!(await db.get('SELECT id FROM categorias LIMIT 1'))) {
    CARDAPIO.forEach((c, ci) => {
      const cid = uid();
      ops.push(['INSERT INTO categorias (id, nome, descricao, ordem, ativo) VALUES (?, ?, ?, ?, 1)', [cid, c.nome, c.descricao || null, ci]]);
      c.itens.forEach((i, ii) => {
        const pid = uid();
        ops.push(['INSERT INTO produtos (id, categoria_id, nome, descricao, preco, preco_promo, foto_url, tag, ordem, ativo, esgotado, destaque) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 0, ?)',
          [pid, cid, i.n, i.d || null, i.p, i.pp ?? null, i.f ? F + i.f : null, i.tag || null, ii, i.destaque || 0]]);
        (i.variacoes || []).forEach(([nome, preco], vi) => ops.push(['INSERT INTO variacoes (id, produto_id, nome, preco, ordem) VALUES (?, ?, ?, ?, ?)', [uid(), pid, nome, preco, vi]]));
        (i.grupos || []).forEach((g, gi) => {
          const gid = uid();
          ops.push(['INSERT INTO grupos_opcoes (id, produto_id, nome, minimo, maximo, ordem) VALUES (?, ?, ?, ?, ?, ?)', [gid, pid, g.nome, g.minimo, g.maximo, gi]]);
          g.opcoes.forEach((o, oi) => ops.push(['INSERT INTO opcoes (id, grupo_id, nome, preco_extra, esgotado, ordem) VALUES (?, ?, ?, 0, 0, ?)', [uid(), gid, o, oi]]));
        });
      });
    });
    BAIRROS.forEach(([nome, taxa], i) => ops.push(['INSERT INTO bairros (id, nome, taxa, ativo, ordem) VALUES (?, ?, ?, 1, ?)', [uid(), nome, taxa, i]]));
    ops.push(['INSERT INTO cupons (id, codigo, tipo, valor, brinde_texto, minimo, so_primeiro_pedido, ativo) VALUES (?, ?, ?, 0, ?, 0, 1, 1)',
      [uid(), 'ALOHA', 'brinde', 'shoyu e hashi de cortesia']]);
  }
  if (dono?.email && dono.senha && !(await db.get('SELECT id FROM usuarios LIMIT 1'))) {
    ops.push(['INSERT INTO usuarios (id, nome, email, senha_hash, papel, ativo, criado_em) VALUES (?, ?, ?, ?, ?, 1, ?)',
      [uid(), dono.nome || 'Dono', dono.email.toLowerCase(), await hashSenha(dono.senha), 'dono', t]]);
  }
  await db.batch(ops);
  return ops.length;
}
