// Ícones vetoriais minimalistas (padrão corporativo)
const UI_ICONS = {
  eye: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>',
  edit: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>',
  trash: '<svg class="ui-icon" viewBox="0 0 24 24"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>',
  download: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>',
  message: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>',
  refresh: '<svg class="ui-icon" viewBox="0 0 24 24"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>',
  copy: '<svg class="ui-icon" viewBox="0 0 24 24"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>',
  save: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/></svg>',
  user: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
  shield: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
  lock: '<svg class="ui-icon" viewBox="0 0 24 24"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
  check: '<svg class="ui-icon" viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg>',
  alert: '<svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
  info: '<svg class="ui-icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
  layers: '<svg class="ui-icon" viewBox="0 0 24 24"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
  login: '<svg class="ui-icon" viewBox="0 0 24 24"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><polyline points="10 17 15 12 10 7"/><line x1="15" y1="12" x2="3" y2="12"/></svg>'
};

/**
 * app.js - Lógica Frontend do Sistema Vetra Orçamentos
 * Totalmente alinhado à planilha do cliente:
 * - Visão Vendedor com cálculo em tempo real e comparativo de fornecedores
 * - Identificação da cotação recomendada / fornecedor recomendado
 * - Histórico de orçamentos com recálculo, duplicação e proposta comercial
 * - Painel Admin com CRUD de Matriz de Preço Matéria, Fornecedores, Escala de Máquina e Acabamentos
 */

// Estado Global da Aplicação
const state = {
  materiais: [],
  fornecedores: [],
  faixasMaquina: [],
  vendedores: [],
  icmsEstados: [],
  orcamentos: [],
  configuracoes: {},
  ultimoCalculo: null,
  usuarioLogado: null,
  perfilAtivo: sessionStorage.getItem('vetra_perfil') || null,
  authToken: sessionStorage.getItem('vetra_auth_token') || '',
  adminAutenticado: false,
  adminToken: sessionStorage.getItem('vetra_admin_token') || '',
  vendedorAtivo: localStorage.getItem('vetra_vendedor_ativo') || '',
  orcamentoVisualizado: null,
  editandoOrcamentoId: null,
  editandoOrcamentoNumero: null,
  orcamentoModificado: false,
  orcamentoSalvo: false
};

function getAuthHeaders(extra = {}) {
  const headers = { ...extra };
  headers['Cache-Control'] = 'no-cache';
  headers['Pragma'] = 'no-cache';
  if (state.authToken) {
    headers['X-Auth-Token'] = state.authToken;
  }
  if (state.vendedorAtivo) {
    headers['X-Vendedor'] = state.vendedorAtivo;
  }
  if (state.adminAutenticado && state.adminToken) {
    headers['X-Admin-Token'] = state.adminToken;
  }
  return headers;
}

// ============================================================================
// Utilitários de Formatação
// ============================================================================

function formatarMoeda(valor, casas = 2) {
  const num = parseFloat(valor) || 0;
  return num.toLocaleString('pt-BR', {
    style: 'currency',
    currency: 'BRL',
    minimumFractionDigits: casas,
    maximumFractionDigits: casas
  });
}

function formatarNumero(valor, casas = 2) {
  const num = parseFloat(valor) || 0;
  return num.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas });
}

function formatarPercentualCA(valor) {
  const num = parseFloat(valor) || 0;
  if (num <= 0) return '';
  if (Number.isInteger(num)) return `${num}%`;
  return `${num.toLocaleString('pt-BR', { minimumFractionDigits: 0, maximumFractionDigits: 2 })}%`;
}

function formatarTelefoneInput(valor) {
  if (!valor) return '';
  let digits = String(valor).replace(/\D/g, '');
  if (digits.length > 11 && digits.startsWith('55')) {
    digits = digits.slice(2);
  }
  if (digits.length > 11) {
    digits = digits.slice(0, 11);
  }
  if (digits.length === 0) return '';
  if (digits.length <= 2) {
    return `(${digits}`;
  }
  if (digits.length <= 6) {
    return `(${digits.slice(0, 2)}) ${digits.slice(2)}`;
  }
  if (digits.length <= 10) {
    return `(${digits.slice(0, 2)}) ${digits.slice(2, 6)}-${digits.slice(6)}`;
  }
  return `(${digits.slice(0, 2)}) ${digits.slice(2, 7)}-${digits.slice(7)}`;
}

function aplicarMascaraTelefone(input) {
  if (!input) return;

  const mascarar = () => {
    const valorOriginal = input.value;
    const formatado = formatarTelefoneInput(valorOriginal);
    if (valorOriginal !== formatado) {
      input.value = formatado;
    }
  };

  input.addEventListener('input', mascarar);
  input.addEventListener('blur', mascarar);
  input.addEventListener('paste', () => setTimeout(mascarar, 10));
}
window.formatarTelefoneInput = formatarTelefoneInput;
window.aplicarMascaraTelefone = aplicarMascaraTelefone;

function mostrarToast(mensagem, tipo = 'success', duracao = 4200) {
  const container = document.getElementById('toast-container');
  if (!container) return;
  if (window._vetraToastTimer) {
    clearTimeout(window._vetraToastTimer);
    window._vetraToastTimer = null;
  }
  // Garantir que nunca apareçam dois avisos simultaneamente
  container.innerHTML = '';
  const toast = document.createElement('div');
  toast.className = `toast toast-${tipo}`;
  const icone = tipo === 'success' ? UI_ICONS.check : (tipo === 'info' ? UI_ICONS.info : UI_ICONS.alert);
  const rotulo = tipo === 'error' ? 'Vetra · Erro' : (tipo === 'warning' ? 'Vetra · Atenção' : (tipo === 'info' ? 'Vetra · Aviso' : 'Vetra'));

  toast.innerHTML = `
    <div class="toast-brand-logo">
      <img src="/static/img/logo_icone.png" alt="Vetra">
    </div>
    <div class="toast-body">
      <div class="toast-header-line">
        <span class="toast-status-icon">${icone}</span>
        <span class="toast-brand-name">${rotulo}</span>
      </div>
      <div class="toast-message"></div>
    </div>
    <button type="button" class="toast-close-btn" aria-label="Fechar notificação">&times;</button>
  `;
  toast.querySelector('.toast-message').textContent = mensagem;
  toast.querySelector('.toast-close-btn').addEventListener('click', () => {
    if (window._vetraToastTimer) {
      clearTimeout(window._vetraToastTimer);
      window._vetraToastTimer = null;
    }
    toast.remove();
  });

  container.appendChild(toast);
  window._vetraToastTimer = setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(20px)';
    setTimeout(() => {
      if (toast.parentNode) toast.remove();
    }, 250);
  }, duracao);
}

// ============================================================================
// Diálogos Próprios do Sistema Vetra (Substitui confirm / alert / prompt)
// ============================================================================
let _vetraDialogCleanup = null;

function abrirDialogoVetra({
  titulo = 'Confirmação',
  mensagem = '',
  modo = 'confirm', // 'confirm' | 'alert' | 'copy'
  textoConfirmar = 'Confirmar',
  textoCancelar = 'Cancelar',
  variante = 'primary', // 'primary' | 'warning' | 'danger'
  textoCopiar = ''
} = {}) {
  return new Promise((resolve) => {
    const overlay = document.getElementById('modal-sistema-vetra');
    if (!overlay) {
      resolve(modo === 'alert');
      return;
    }

    if (typeof _vetraDialogCleanup === 'function') {
      _vetraDialogCleanup(false);
    }

    const elTitulo = document.getElementById('vetra-dialog-titulo');
    const elMensagem = document.getElementById('vetra-dialog-mensagem');
    const elIconWrap = document.getElementById('vetra-dialog-icon-wrap');
    const elCopyArea = document.getElementById('vetra-dialog-copy-area');
    const elTextarea = document.getElementById('vetra-dialog-textarea');
    const btnConfirmar = document.getElementById('vetra-dialog-btn-confirmar');
    const btnCancelar = document.getElementById('vetra-dialog-btn-cancelar');
    const btnFechar = document.getElementById('vetra-dialog-btn-fechar');

    elTitulo.textContent = titulo;
    elMensagem.textContent = mensagem;

    // Ícone e variante visual
    elIconWrap.className = 'vetra-dialog-icon-wrap';
    if (variante === 'danger') {
      elIconWrap.classList.add('variante-danger');
      elIconWrap.innerHTML = UI_ICONS.trash;
    } else if (variante === 'warning') {
      elIconWrap.classList.add('variante-warning');
      elIconWrap.innerHTML = UI_ICONS.alert;
    } else if (modo === 'copy') {
      elIconWrap.innerHTML = UI_ICONS.copy;
    } else {
      elIconWrap.innerHTML = UI_ICONS.info;
    }

    // Área de cópia (substitui window.prompt)
    if (modo === 'copy') {
      elCopyArea.style.display = 'block';
      elTextarea.value = textoCopiar || '';
    } else {
      elCopyArea.style.display = 'none';
      elTextarea.value = '';
    }

    // Botões do rodapé
    btnConfirmar.textContent = textoConfirmar;
    btnConfirmar.className = 'btn-action ' + (
      variante === 'danger' ? 'btn-vetra-danger'
        : (variante === 'warning' ? 'btn-vetra-warning' : 'btn-primary')
    );

    if (modo === 'alert') {
      btnCancelar.style.display = 'none';
    } else {
      btnCancelar.style.display = 'inline-flex';
      btnCancelar.textContent = textoCancelar;
    }

    const finalizar = (resultado) => {
      overlay.style.display = 'none';
      btnConfirmar.removeEventListener('click', onConfirmar);
      btnCancelar.removeEventListener('click', onCancelar);
      btnFechar.removeEventListener('click', onCancelar);
      overlay.removeEventListener('click', onBackdrop);
      document.removeEventListener('keydown', onKeydown, true);
      _vetraDialogCleanup = null;
      resolve(resultado);
    };

    const onConfirmar = () => {
      if (modo === 'copy' && elTextarea) {
        try {
          elTextarea.focus();
          elTextarea.select();
          document.execCommand('copy');
          mostrarToast('Texto copiado para a área de transferência.');
        } catch (e) {}
      }
      finalizar(true);
    };

    const onCancelar = () => finalizar(false);

    const onBackdrop = (e) => {
      if (e.target === overlay) finalizar(false);
    };

    const onKeydown = (e) => {
      if (e.key === 'Escape') {
        e.preventDefault();
        e.stopImmediatePropagation();
        finalizar(false);
      } else if (e.key === 'Enter' && document.activeElement !== btnCancelar && document.activeElement !== elTextarea) {
        e.preventDefault();
        e.stopImmediatePropagation();
        onConfirmar();
      }
    };

    _vetraDialogCleanup = finalizar;
    btnConfirmar.addEventListener('click', onConfirmar);
    btnCancelar.addEventListener('click', onCancelar);
    btnFechar.addEventListener('click', onCancelar);
    overlay.addEventListener('click', onBackdrop);
    document.addEventListener('keydown', onKeydown, true);

    overlay.style.display = 'flex';
    setTimeout(() => {
      if (modo === 'copy' && elTextarea) {
        elTextarea.focus();
        elTextarea.select();
      } else {
        btnConfirmar.focus();
      }
    }, 30);
  });
}

function vetraConfirm(opcoes) {
  const cfg = typeof opcoes === 'string' ? { mensagem: opcoes } : (opcoes || {});
  return abrirDialogoVetra({ modo: 'confirm', ...cfg });
}

function vetraAlert(opcoes) {
  const cfg = typeof opcoes === 'string' ? { mensagem: opcoes } : (opcoes || {});
  return abrirDialogoVetra({ modo: 'alert', textoConfirmar: cfg.textoOk || 'Entendi', ...cfg });
}

function vetraCopyDialog(opcoes) {
  const cfg = opcoes || {};
  return abrirDialogoVetra({
    modo: 'copy',
    titulo: cfg.titulo || 'Copiar Conteúdo',
    mensagem: cfg.mensagem || 'Selecione o texto abaixo ou clique em Copiar.',
    textoConfirmar: 'Copiar e Fechar',
    textoCancelar: 'Fechar',
    textoCopiar: cfg.textoCopiar || ''
  });
}

window.vetraConfirm = vetraConfirm;
window.vetraAlert = vetraAlert;
window.vetraCopyDialog = vetraCopyDialog;

function fecharModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.style.display = 'none';
}

function abrirModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.style.display = 'flex';
}

// ============================================================================
// Gerenciamento de Login e Sessão
// ============================================================================

window.alternarPerfilLogin = function(perfil) {
  const btnVend = document.getElementById('tab-btn-vendedor');
  const btnAdmin = document.getElementById('tab-btn-admin');
  const formVend = document.getElementById('form-login-vendedor-novo');
  const formAdmin = document.getElementById('form-login-admin-novo');
  const alerta = document.getElementById('login-alerta-erro');
  if (alerta) alerta.style.display = 'none';

  if (perfil === 'admin') {
    if (btnVend) btnVend.classList.remove('active');
    if (btnAdmin) btnAdmin.classList.add('active');
    if (formVend) formVend.style.display = 'none';
    if (formAdmin) formAdmin.style.display = 'block';
    const inputSenha = document.getElementById('login-admin-senha');
    if (inputSenha) {
      inputSenha.value = '';
      inputSenha.focus();
    }
  } else {
    if (btnAdmin) btnAdmin.classList.remove('active');
    if (btnVend) btnVend.classList.add('active');
    if (formAdmin) formAdmin.style.display = 'none';
    if (formVend) formVend.style.display = 'block';
    const inputVend = document.getElementById('login-vendedor-input');
    const inputSenha = document.getElementById('login-vendedor-senha');
    if (inputSenha) inputSenha.value = '';
    if (inputVend) {
      inputVend.focus();
    }
  }
};

window.toggleVisibilidadeSenha = function(inputId, btnEl) {
  const input = document.getElementById(inputId);
  if (!input) return;
  const isPass = input.type === 'password';
  input.type = isPass ? 'text' : 'password';
  const btn = btnEl || (input.parentElement ? input.parentElement.querySelector('.btn-toggle-password') : null);
  if (btn) {
    btn.title = isPass ? 'Ocultar senha' : 'Ver senha';
  }
};

window.submeterLoginVendedor = async function() {
  const alerta = document.getElementById('login-alerta-erro');
  const alertaTexto = document.getElementById('login-alerta-texto');
  const btnSubmit = document.getElementById('btn-submit-vendedor');
  const inputVend = document.getElementById('login-vendedor-input');
  const inputSenha = document.getElementById('login-vendedor-senha');

  const vendedor = (inputVend ? inputVend.value : '').trim();
  const senha = (inputSenha ? inputSenha.value : '').trim();

  if (!vendedor) {
    if (alerta && alertaTexto) {
      alertaTexto.textContent = 'Por favor, digite seu nome ou e-mail de vendedor.';
      alerta.style.display = 'flex';
    }
    inputVend?.focus();
    return;
  }

  if (!senha) {
    if (alerta && alertaTexto) {
      alertaTexto.textContent = 'Por favor, informe sua senha de acesso.';
      alerta.style.display = 'flex';
    }
    inputSenha?.focus();
    return;
  }

  if (btnSubmit) {
    btnSubmit.disabled = true;
    btnSubmit.textContent = 'Conectando...';
  }

  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ usuario: vendedor, senha: senha })
    });
    const data = await res.json();
    if (data.sucesso) {
      if (alerta) alerta.style.display = 'none';
      aplicarSessaoAutenticada(data);
      mostrarToast(`Bem-vindo(a), ${data.usuario.nome}!`);
    } else {
      if (alerta && alertaTexto) {
        alertaTexto.textContent = data.erro || 'Usuário ou senha incorretos.';
        alerta.style.display = 'flex';
      }
    }
  } catch (err) {
    console.error('Erro no login:', err);
    if (alerta && alertaTexto) {
      alertaTexto.textContent = 'Erro de comunicação com o servidor.';
      alerta.style.display = 'flex';
    }
  } finally {
    if (btnSubmit) {
      btnSubmit.disabled = false;
      btnSubmit.innerHTML = `<span class="icon">${UI_ICONS.login}</span> Entrar como Vendedor`;
    }
  }
};

window.submeterLoginAdmin = async function() {
  const alerta = document.getElementById('login-alerta-erro');
  const alertaTexto = document.getElementById('login-alerta-texto');
  const btnSubmit = document.getElementById('btn-submit-admin');
  const inputSenha = document.getElementById('login-admin-senha');
  const senha = inputSenha ? inputSenha.value.trim() : '';

  if (!senha) {
    if (alerta && alertaTexto) {
      alertaTexto.textContent = 'Por favor, digite a senha de administrador.';
      alerta.style.display = 'flex';
    }
    return;
  }

  if (btnSubmit) {
    btnSubmit.disabled = true;
    btnSubmit.textContent = 'Verificando...';
  }

  try {
    const res = await fetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ usuario: 'admin', senha: senha })
    });
    const data = await res.json();
    if (data.sucesso) {
      if (alerta) alerta.style.display = 'none';
      aplicarSessaoAutenticada(data);
      mostrarToast('Acesso de Administrador concedido!');
    } else {
      if (alerta && alertaTexto) {
        alertaTexto.textContent = data.erro || 'Senha de administrador incorreta.';
        alerta.style.display = 'flex';
      }
    }
  } catch (err) {
    console.error('Erro no login admin:', err);
    if (alerta && alertaTexto) {
      alertaTexto.textContent = 'Erro de comunicação com o servidor.';
      alerta.style.display = 'flex';
    }
  } finally {
    if (btnSubmit) {
      btnSubmit.disabled = false;
      btnSubmit.innerHTML = `<span class="icon">${UI_ICONS.shield}</span> Entrar como Administrador`;
    }
  }
};

// ============================================================================
// Limpeza Estrita de Formulário & Detecção de Orçamento Não Salvo
// ============================================================================

function limparFormularioCompletoSilencioso() {
  const cNome = document.getElementById('cliente_nome');
  if (cNome) cNome.value = '';

  const cContato = document.getElementById('cliente_contato');
  if (cContato) cContato.value = '';

  const cDesc = document.getElementById('descricao_produto');
  if (cDesc) cDesc.value = '';

  const cTel1 = document.getElementById('cliente_telefone');
  if (cTel1) cTel1.value = '';

  const cTel2 = document.getElementById('cliente_telefone2');
  if (cTel2) cTel2.value = '';

  const cMat = document.getElementById('material_id');
  if (cMat) cMat.value = '';

  const cAlt = document.getElementById('altura_mm');
  if (cAlt) cAlt.value = '0';

  const cLarg = document.getElementById('largura_mm');
  if (cLarg) cLarg.value = '0';

  const cMod = document.getElementById('qtd_modelos');
  if (cMod) cMod.value = '0';

  const cTir = document.getElementById('tiragem');
  if (cTir) cTir.value = '0';

  const cPistas = document.getElementById('pistas');
  if (cPistas) cPistas.value = '1';

  const cQtdRolo = document.getElementById('quantidade_por_rolo');
  if (cQtdRolo) cQtdRolo.value = '';

  document.querySelectorAll('.quick-qty-buttons .btn-qty').forEach(btn => btn.classList.remove('active'));

  const chkLam = document.getElementById('chk_laminacao');
  if (chkLam) chkLam.checked = false;

  const chkVer = document.getElementById('chk_verniz');
  if (chkVer) chkVer.checked = false;

  const chkHot = document.getElementById('chk_hot_stamping');
  if (chkHot) chkHot.checked = false;

  const chkSer = document.getElementById('chk_serigrafia');
  if (chkSer) chkSer.checked = false;

  const containerAdic = document.getElementById('container-itens-adicionais');
  if (containerAdic) containerAdic.innerHTML = '';

  const cUf = document.getElementById('estado_destino');
  if (cUf) cUf.value = 'PR';

  const cFrete = document.getElementById('valor_frete');
  if (cFrete) cFrete.value = '0.00';

  const cComissao = document.getElementById('comissao_agencia');
  if (cComissao) cComissao.value = '';

  const cCond = document.getElementById('condicoes_pagamento');
  if (cCond) cCond.value = '28 dias';

  const cPrazo = document.getElementById('prazo_entrega');
  if (cPrazo) cPrazo.value = '5 a 7 dias úteis';

  const cObs = document.getElementById('observacoes');
  if (cObs) cObs.value = '';

  if (typeof atualizarHintIcmsSelecionado === 'function') {
    atualizarHintIcmsSelecionado();
  }

  if (typeof cancelarEdicao === 'function') {
    cancelarEdicao();
  }

  if (typeof resetarResultadosCalculo === 'function') {
    resetarResultadosCalculo();
  }

  if (typeof atualizarEstadoBotaoAdicionarItem === 'function') {
    atualizarEstadoBotaoAdicionarItem();
  }

  state.ultimoCalculo = null;
  state.orcamentoModificado = false;
  state.orcamentoSalvo = false;
}

function temOrcamentoNaoSalvo() {
  if (state.editandoOrcamentoId) return true;
  if (state.orcamentoModificado) return true;

  const nome = (document.getElementById('cliente_nome')?.value || '').trim();
  const contato = (document.getElementById('cliente_contato')?.value || '').trim();
  const desc = (document.getElementById('descricao_produto')?.value || '').trim();
  const fone1 = (document.getElementById('cliente_telefone')?.value || '').trim();
  const fone2 = (document.getElementById('cliente_telefone2')?.value || '').trim();
  const mat = document.getElementById('material_id')?.value || '';
  const alt = parseFloat(document.getElementById('altura_mm')?.value) || 0;
  const larg = parseFloat(document.getElementById('largura_mm')?.value) || 0;
  const tir = parseFloat(document.getElementById('tiragem')?.value) || 0;
  const modelos = parseFloat(document.getElementById('qtd_modelos')?.value) || 0;
  const obs = (document.getElementById('observacoes')?.value || '').trim();
  const frete = parseFloat(document.getElementById('valor_frete')?.value) || 0;

  const chkLam = document.getElementById('chk_laminacao')?.checked;
  const chkVer = document.getElementById('chk_verniz')?.checked;
  const chkHot = document.getElementById('chk_hot_stamping')?.checked;
  const chkSer = document.getElementById('chk_serigrafia')?.checked;

  const temPreenchimento = Boolean(
    nome || contato || desc || fone1 || fone2 || mat || 
    alt > 0 || larg > 0 || tir > 0 || modelos > 0 || 
    obs || frete > 0 || chkLam || chkVer || chkHot || chkSer
  );

  if (temPreenchimento) {
    if (state.orcamentoSalvo && !state.orcamentoModificado) {
      return false;
    }
    return true;
  }
  return false;
}

// ============================================================================
// Meu Perfil & Alteração de Senha
// ============================================================================

window.abrirModalPerfil = function() {
  const modal = document.getElementById('modal-perfil-usuario');
  if (!modal) return;

  const nomeEl = document.getElementById('perfil-info-nome');
  const roleEl = document.getElementById('perfil-info-role');
  const emailEl = document.getElementById('perfil-info-email');
  const boxEmail = document.getElementById('perfil-info-box-email');

  const usuario = state.usuarioLogado || {};
  const perfil = state.perfilAtivo || (state.adminAutenticado ? 'admin' : 'vendedor');

  if (nomeEl) {
    nomeEl.textContent = usuario.nome || (perfil === 'admin' ? 'Administrador' : state.vendedorAtivo || 'Vendedor');
  }

  if (roleEl) {
    if (perfil === 'admin') {
      roleEl.textContent = 'Administrador';
      roleEl.className = 'user-role-badge role-admin';
    } else {
      roleEl.textContent = 'Vendedor';
      roleEl.className = 'user-role-badge';
    }
  }

  if (usuario.email) {
    if (emailEl) emailEl.textContent = usuario.email;
    if (boxEmail) boxEmail.style.display = 'flex';
  } else {
    if (boxEmail) boxEmail.style.display = 'none';
  }

  // Limpar campos de senha
  const sAntiga = document.getElementById('perfil-senha-antiga');
  const sNova = document.getElementById('perfil-senha-nova');
  const sConfirma = document.getElementById('perfil-senha-confirma');
  if (sAntiga) sAntiga.value = '';
  if (sNova) sNova.value = '';
  if (sConfirma) sConfirma.value = '';

  const alerta = document.getElementById('perfil-alerta-status');
  if (alerta) alerta.style.display = 'none';

  modal.style.display = 'flex';
  if (sAntiga) sAntiga.focus();
};

window.submeterAlteracaoSenhaPerfil = async function() {
  const sAntiga = (document.getElementById('perfil-senha-antiga')?.value || '').trim();
  const sNova = (document.getElementById('perfil-senha-nova')?.value || '').trim();
  const sConfirma = (document.getElementById('perfil-senha-confirma')?.value || '').trim();

  const alerta = document.getElementById('perfil-alerta-status');
  const alertaTexto = document.getElementById('perfil-alerta-texto');
  const alertaIcon = document.getElementById('perfil-alerta-icon');
  const btnSubmit = document.getElementById('btn-submit-alterar-senha');

  function mostrarErroPerfil(msg) {
    if (alerta && alertaTexto) {
      alerta.className = 'login-alert';
      alerta.style.display = 'flex';
      alerta.style.backgroundColor = '';
      alerta.style.borderColor = '';
      alerta.style.color = '';
      alertaTexto.textContent = msg;
      if (alertaIcon) alertaIcon.innerHTML = UI_ICONS.alert;
    }
  }

  function mostrarSucessoPerfil(msg) {
    if (alerta && alertaTexto) {
      alerta.className = 'login-alert login-alert-success';
      alerta.style.display = 'flex';
      alerta.style.backgroundColor = '#ecfdf5';
      alerta.style.borderColor = '#6ee7b7';
      alerta.style.color = '#065f46';
      alertaTexto.textContent = msg;
      if (alertaIcon) alertaIcon.innerHTML = UI_ICONS.check;
    }
  }

  if (!sAntiga) {
    mostrarErroPerfil('Por favor, informe sua senha atual/antiga.');
    document.getElementById('perfil-senha-antiga')?.focus();
    return;
  }

  if (!sNova) {
    mostrarErroPerfil('Por favor, informe a nova senha.');
    document.getElementById('perfil-senha-nova')?.focus();
    return;
  }

  if (sNova.length < 4) {
    mostrarErroPerfil('A nova senha deve possuir pelo menos 4 caracteres.');
    document.getElementById('perfil-senha-nova')?.focus();
    return;
  }

  if (sNova !== sConfirma) {
    mostrarErroPerfil('A nova senha e a confirmação não coincidem.');
    document.getElementById('perfil-senha-confirma')?.focus();
    return;
  }

  if (btnSubmit) {
    btnSubmit.disabled = true;
    btnSubmit.textContent = 'Salvando...';
  }

  try {
    const res = await fetch('/api/perfil/alterar-senha', {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({
        senha_antiga: sAntiga,
        nova_senha: sNova,
        confirmar_senha: sConfirma
      })
    });

    const data = await res.json();
    if (res.ok && data.sucesso) {
      mostrarSucessoPerfil(data.mensagem || 'Senha alterada com sucesso!');
      mostrarToast('Senha atualizada com sucesso em todos os cadastros!');

      // Sincronizar em todos os lugares da interface
      if (state.usuarioLogado) {
        state.usuarioLogado.senha = sNova;
      }

      // Se for Administrador, atualizar imediatamente o campo de senha do admin na aba Administração
      const inputSenhaAdminCfg = document.getElementById('cfg_senha_admin');
      if (inputSenhaAdminCfg && (state.perfilAtivo === 'admin' || state.adminAutenticado)) {
        inputSenhaAdminCfg.value = sNova;
        if (state.configuracoes) state.configuracoes.senha_admin = sNova;
      }

      // Sincronizar tabela de vendedores do painel Admin se carregada
      if (typeof carregarVendedoresAdmin === 'function' && state.adminAutenticado) {
        carregarVendedoresAdmin();
      }

      setTimeout(() => {
        window.fecharModal('modal-perfil-usuario');
      }, 1200);
    } else {
      mostrarErroPerfil(data.erro || 'Não foi possível alterar a senha.');
    }
  } catch (err) {
    console.error('Erro ao alterar senha:', err);
    mostrarErroPerfil('Erro de comunicação com o servidor.');
  } finally {
    if (btnSubmit) {
      btnSubmit.disabled = false;
      btnSubmit.innerHTML = `<span class="icon">${UI_ICONS.save}</span> Salvar Nova Senha`;
    }
  }
};

function aplicarSessaoAutenticada(data) {
  // Garantir que todos os campos comecem limpos e vazios para o novo usuário
  limparFormularioCompletoSilencioso();

  const perfil = data.perfil;
  const usuario = data.usuario || {};
  const token = data.token;

  state.authToken = token;
  state.usuarioLogado = usuario;
  state.perfilAtivo = perfil;

  sessionStorage.setItem('vetra_auth_token', token);
  sessionStorage.setItem('vetra_perfil', perfil);

  if (perfil === 'admin') {
    state.adminAutenticado = true;
    state.adminToken = data.admin_token || token;
    sessionStorage.setItem('vetra_admin_token', state.adminToken);
  } else {
    state.adminAutenticado = false;
    state.adminToken = '';
    sessionStorage.removeItem('vetra_admin_token');
    state.vendedorAtivo = usuario.nome;
    localStorage.setItem('vetra_vendedor_ativo', usuario.nome);
  }

  // Ocultar modal de login
  fecharModalLogin();

  // Atualizar cabeçalho (Header)
  atualizarCabecalhoUsuario(perfil, usuario);

  // Atualizar visibilidade de abas por perfil
  atualizarVisibilidadeAbas(perfil);

  // Atualizar campos do simulador de orçamento
  const selectFormVend = document.getElementById('vendedor');
  if (selectFormVend) {
    if (perfil === 'vendedor') {
      selectFormVend.value = usuario.nome;
      selectFormVend.disabled = true;
    } else {
      selectFormVend.disabled = false;
    }
  }

  // Exibir ou ocultar filtros de admin no histórico
  const wrapFiltro = document.getElementById('wrapper-filtro-vendedor-admin');
  if (wrapFiltro) {
    wrapFiltro.style.display = perfil === 'admin' ? 'flex' : 'none';
  }

  // Carregar dados autenticados completos
  carregarDadosCompletosAutenticados().then(() => {
    // Mantém formulário limpo sem cálculo com dados de testes passados
  });
}

function atualizarCabecalhoUsuario(perfil, usuario) {
  const iconEl = document.getElementById('user-pill-icon');
  const nomeEl = document.getElementById('user-pill-nome');
  const roleEl = document.getElementById('user-pill-role');
  const boxEl = document.getElementById('user-session-box');

  if (!perfil) {
    if (boxEl) boxEl.style.display = 'none';
    return;
  }

  if (boxEl) boxEl.style.display = 'inline-flex';

  if (perfil === 'admin') {
    if (iconEl) iconEl.innerHTML = UI_ICONS.shield;
    if (nomeEl) nomeEl.textContent = 'Administrador';
    if (roleEl) {
      roleEl.textContent = 'Administrador';
      roleEl.className = 'user-role-badge role-admin';
    }
  } else {
    if (iconEl) iconEl.innerHTML = UI_ICONS.user;
    if (nomeEl) nomeEl.textContent = (usuario && usuario.nome) || state.vendedorAtivo || 'Vendedor';
    if (roleEl) {
      roleEl.textContent = '(Vendedor)';
      roleEl.className = 'user-role-badge';
    }
  }
}

function atualizarVisibilidadeAbas(perfil) {
  const btnTabAdmin = document.getElementById('btn-tab-admin');
  const tabAdmin = document.getElementById('tab-admin');
  const adminPanel = document.getElementById('admin-panel');

  if (perfil === 'admin') {
    if (btnTabAdmin) btnTabAdmin.style.display = 'inline-flex';
    if (adminPanel) adminPanel.style.display = 'block';
  } else {
    if (btnTabAdmin) btnTabAdmin.style.display = 'none';
    if (tabAdmin && tabAdmin.classList.contains('active')) {
      document.getElementById('btn-tab-orcamento')?.click();
    }
  }
}

function abrirModalLogin() {
  const modal = document.getElementById('modal-login-sistema');
  if (modal) modal.style.display = 'flex';
  const alerta = document.getElementById('login-alerta-erro');
  if (alerta) alerta.style.display = 'none';

  const inVend = document.getElementById('login-vendedor-input');
  if (inVend) inVend.value = '';
  const sVend = document.getElementById('login-vendedor-senha');
  if (sVend) {
    sVend.value = '';
    sVend.type = 'password';
  }
  const sAdmin = document.getElementById('login-admin-senha');
  if (sAdmin) {
    sAdmin.value = '';
    sAdmin.type = 'password';
  }

  window.alternarPerfilLogin('vendedor');
}

function fecharModalLogin() {
  const modal = document.getElementById('modal-login-sistema');
  if (modal) modal.style.display = 'none';
}

window.fazerLogout = async function(forcar = false) {
  // Confirmar saída do sistema (com aviso reforçado se houver orçamento não salvo)
  if (!forcar) {
    const temPendente = temOrcamentoNaoSalvo();
    const querSair = await vetraConfirm({
      titulo: temPendente ? 'Orçamento Não Salvo' : 'Encerrar Sessão',
      mensagem: temPendente
        ? 'Você possui um orçamento em andamento que ainda não foi salvo.\n\nSe sair agora, todos os dados digitados serão perdidos. Deseja realmente sair?'
        : 'Deseja realmente sair do sistema Vetra?',
      textoConfirmar: 'Sair do Sistema',
      textoCancelar: 'Permanecer',
      variante: temPendente ? 'warning' : 'primary'
    });
    if (!querSair) {
      return false;
    }
  }

  try {
    await fetch('/api/logout', {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ token: state.authToken || state.adminToken })
    });
  } catch (e) {}

  state.authToken = '';
  state.usuarioLogado = null;
  state.perfilAtivo = null;
  state.adminAutenticado = false;
  state.adminToken = '';
  state.vendedorAtivo = '';

  sessionStorage.removeItem('vetra_auth_token');
  sessionStorage.removeItem('vetra_perfil');
  sessionStorage.removeItem('vetra_admin_token');
  localStorage.removeItem('vetra_vendedor_ativo');

  // Limpar todos os campos do formulário para garantir que NADA persista para o próximo login
  limparFormularioCompletoSilencioso();

  // Ocultar caixa de usuário do cabeçalho
  atualizarCabecalhoUsuario(null);

  // Voltar para tab de orçamentos
  document.getElementById('btn-tab-orcamento')?.click();

  // Ocultar aba admin
  atualizarVisibilidadeAbas(null);

  // Reabrir modal de login (bloqueando a tela)
  abrirModalLogin();

  mostrarToast('Sessão finalizada com sucesso.');
  return true;
};

async function verificarSessaoInicial() {
  if (!state.authToken && !state.adminToken) {
    abrirModalLogin();
    return false;
  }

  try {
    const res = await fetch('/api/me', { headers: getAuthHeaders() });
    const data = await res.json();
    if (data.autenticado) {
      aplicarSessaoAutenticada({
        sucesso: true,
        perfil: data.perfil,
        token: data.token || state.authToken || state.adminToken,
        admin_token: data.perfil === 'admin' ? (data.token || state.adminToken) : null,
        usuario: data.usuario
      });
      return true;
    } else {
      abrirModalLogin();
      return false;
    }
  } catch (e) {
    console.error('Erro na verificação de sessão:', e);
    abrirModalLogin();
    return false;
  }
}

async function carregarDadosPublicosLogin() {
  try {
    await Promise.all([
      carregarVendedores(),
      carregarConfiguracoes(),
      carregarSelectEstados()
    ]);
  } catch (err) {
    console.error('Erro ao carregar dados públicos de login:', err);
  }
}

async function carregarDadosCompletosAutenticados() {
  try {
    await Promise.all([
      carregarConfiguracoes(),
      carregarSelectEstados(),
      carregarMateriais(),
      carregarFornecedores(),
      carregarFaixasMaquina(),
      carregarVendedores()
    ]);
    await carregarOrcamentos();
  } catch (err) {
    console.error('Erro ao carregar dados autenticados do sistema:', err);
  }
}

// ============================================================================
// Monitoramento Ativo em Tempo Real do Status do Servidor (Heartbeat)
// ============================================================================

let statusServidorOnline = true;
let monitorIntervalId = null;
let primeiroStatusChecado = false;

function atualizarStatusServidorVisual(online, info = '') {
  const badge = document.getElementById('server-status-badge');
  const text = document.getElementById('server-status-text');

  const loginFooter = document.getElementById('login-footer-status');
  const loginText = document.getElementById('login-status-text');

  if (online) {
    if (badge) {
      badge.classList.remove('offline', 'checking');
      badge.title = `Servidor Vetra conectado e respondendo normalmente${info ? ` (${info})` : ''}`;
    }
    if (text) {
      text.textContent = 'Servidor Online';
    }
    if (loginFooter) {
      loginFooter.classList.remove('offline');
    }
    if (loginText) {
      loginText.textContent = 'Servidor Vetra Ativo';
    }

    if (primeiroStatusChecado && !statusServidorOnline) {
      mostrarToast('Conexão com o servidor restabelecida!', 'success');
    }
    statusServidorOnline = true;
  } else {
    if (badge) {
      badge.classList.remove('checking');
      badge.classList.add('offline');
      badge.title = `Não foi possível comunicar com o servidor. Verifique se o servidor está ativo.${info ? ` (${info})` : ''}`;
    }
    if (text) {
      text.textContent = 'Servidor Offline';
    }
    if (loginFooter) {
      loginFooter.classList.add('offline');
    }
    if (loginText) {
      loginText.textContent = 'Servidor Indisponível / Offline';
    }

    if (primeiroStatusChecado && statusServidorOnline) {
      mostrarToast('Conexão com o servidor perdida! Verifique se o servidor está ativo.', 'error');
    }
    statusServidorOnline = false;
  }
  primeiroStatusChecado = true;
}

async function verificarStatusServidor() {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 3500);

  try {
    const res = await fetch('/api/status?_t=' + Date.now(), {
      method: 'GET',
      cache: 'no-store',
      signal: controller.signal
    });
    clearTimeout(timeoutId);

    if (res.ok) {
      const data = await res.json();
      atualizarStatusServidorVisual(true, data.timestamp || '');
      return true;
    } else {
      throw new Error(`HTTP ${res.status}`);
    }
  } catch (err) {
    clearTimeout(timeoutId);
    atualizarStatusServidorVisual(false, err.name === 'AbortError' ? 'Tempo limite esgotado' : 'Sem resposta do servidor');
    return false;
  }
}

function iniciarMonitorConexaoServidor() {
  // Verificação imediata
  verificarStatusServidor();

  // Polling a cada 5 segundos
  if (monitorIntervalId) clearInterval(monitorIntervalId);
  monitorIntervalId = setInterval(() => {
    verificarStatusServidor();
  }, 5000);

  // Monitorar eventos nativos de rede do navegador
  window.addEventListener('offline', () => {
    atualizarStatusServidorVisual(false, 'Computador desconectado da rede');
  });

  window.addEventListener('online', () => {
    verificarStatusServidor();
  });
}

window.marcarServidorOffline = function(motivo) {
  atualizarStatusServidorVisual(false, motivo || 'Falha de requisição');
};

// ============================================================================
// Inicialização do Sistema
// ============================================================================

document.addEventListener('DOMContentLoaded', async () => {
  // Iniciar monitoramento ativo do servidor em tempo real
  iniciarMonitorConexaoServidor();

  configurarNavegacao();
  configurarEventosFormulario();
  configurarBotoesRapidosQtd();
  configurarFiltrosHistorico();
  configurarModais();

  // Alerta nativo ao tentar fechar ou recarregar a janela com orçamento não salvo
  window.addEventListener('beforeunload', function(e) {
    if (typeof temOrcamentoNaoSalvo === 'function' && temOrcamentoNaoSalvo()) {
      e.preventDefault();
      e.returnValue = 'Você possui um orçamento em andamento não salvo. Deseja realmente sair?';
      return e.returnValue;
    }
  });

  // Limpeza inicial garantida dos campos de simulação
  limparFormularioCompletoSilencioso();

  // 1. Carregar lista de vendedores e dados públicos para o formulário de login
  await carregarDadosPublicosLogin();

  // 2. Verificar se já existe uma sessão válida (se não, modal já bloqueia tela)
  const autenticado = await verificarSessaoInicial();

  // 3. Se autenticado, carregar o restante dos dados do sistema mantendo o formulário limpo
  if (autenticado) {
    await carregarDadosCompletosAutenticados();
  }
});

function configurarModais() {
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      window.fecharMenuAcoes();
      document.querySelectorAll('.modal-overlay').forEach(m => m.style.display = 'none');
    }
  });

  document.querySelectorAll('.modal-overlay').forEach(modal => {
    modal.addEventListener('click', (e) => {
      if (e.target === modal) {
        modal.style.display = 'none';
      }
    });
  });

  // Fechamento inteligente do menu flutuante de ações da tabela
  document.addEventListener('click', (e) => {
    if (!e.target.closest('#menu-acoes-popover') && !e.target.closest('.btn-table-menu-trigger')) {
      window.fecharMenuAcoes();
    }
  });
  window.addEventListener('scroll', () => window.fecharMenuAcoes(), true);
  window.addEventListener('resize', () => window.fecharMenuAcoes());
}

async function carregarDadosIniciais() {
  try {
    await Promise.all([
      carregarConfiguracoes(),
      carregarMateriais(),
      carregarFornecedores(),
      carregarFaixasMaquina(),
      carregarVendedores()
    ]);
    await carregarOrcamentos();
  } catch (err) {
    console.error('Erro ao carregar dados:', err);
    mostrarToast('Erro ao carregar dados do servidor', 'error');
  }
}

// ============================================================================
// Navegação por Abas
// ============================================================================

function configurarNavegacao() {
  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const targetId = btn.getAttribute('data-tab');

      // Proteção de acesso à aba admin
      if (targetId === 'tab-admin' && !state.adminAutenticado) {
        mostrarToast('Acesso restrito ao Administrador. Faça login como admin.', 'error');
        abrirModalLogin();
        window.alternarPerfilLogin('admin');
        return;
      }

      document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));

      btn.classList.add('active');
      const targetTab = document.getElementById(targetId);
      if (targetTab) targetTab.classList.add('active');

      if (targetId === 'tab-historico') {
        carregarOrcamentos();
      } else if (targetId === 'tab-admin') {
        const adminPanel = document.getElementById('admin-panel');
        if (adminPanel) adminPanel.style.display = 'block';
        carregarMateriaisAdmin();
      }
    });
  });

  // Subnavegação Admin
  document.querySelectorAll('.subnav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.subnav-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.subtab-content').forEach(s => s.classList.remove('active'));

      btn.classList.add('active');
      const subtarget = btn.getAttribute('data-subtab');
      const targetSub = document.getElementById(subtarget);
      if (targetSub) targetSub.classList.add('active');

      if (subtarget === 'admin-materiais') carregarMateriaisAdmin();
      if (subtarget === 'admin-fornecedores') carregarFornecedoresAdmin();
      if (subtarget === 'admin-maquina') carregarFaixasMaquinaAdmin();
      if (subtarget === 'admin-limites') carregarLimitesAdmin();
      if (subtarget === 'admin-parametros') carregarParametrosAdmin();
      if (subtarget === 'admin-vendedores') carregarVendedoresAdmin();
      if (subtarget === 'admin-icms') carregarIcmsAdmin();
      if (subtarget === 'admin-historico') carregarHistoricoAdmin();
    });
  });

  // Atalho Novo Orçamento
  const btnAtalho = document.getElementById('btn-novo-orcamento-atalho');
  if (btnAtalho) {
    btnAtalho.addEventListener('click', () => {
      document.getElementById('btn-tab-orcamento').click();
    });
  }
}

// ============================================================================
// Eventos do Simulador Comercial (Cálculo em Tempo Real)
// ============================================================================

let debounceTimer = null;

function configurarEventosFormulario() {
  const form = document.getElementById('form-orcamento');
  if (!form) return;

  // Recalcular instantaneamente ao alterar inputs e registrar alteração
  form.addEventListener('input', () => {
    state.orcamentoModificado = true;
    state.orcamentoSalvo = false;
    atualizarEstadoBotaoAdicionarItem();
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(executarCalculoLive, 80);
  });

  form.addEventListener('change', () => {
    state.orcamentoModificado = true;
    state.orcamentoSalvo = false;
    atualizarEstadoBotaoAdicionarItem();
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(executarCalculoLive, 50);
  });

  atualizarEstadoBotaoAdicionarItem();

  // Ações de Botões
  const btnSalvar = document.getElementById('btn-salvar-orcamento');
  if (btnSalvar) btnSalvar.addEventListener('click', salvarOrcamento);

  const btnImprimir = document.getElementById('btn-imprimir-proposta');
  if (btnImprimir) btnImprimir.addEventListener('click', abrirPropostaDoCalculoAtual);

  const btnLimpar = document.getElementById('btn-limpar-form');
  if (btnLimpar) btnLimpar.addEventListener('click', limparFormulario);

  const selEstado = document.getElementById('estado_destino');
  if (selEstado) selEstado.addEventListener('change', atualizarHintIcmsSelecionado);

  // Máscara de Telefone / WhatsApp no formato (00) 00000-0000
  const telCliente = document.getElementById('cliente_telefone');
  if (telCliente) aplicarMascaraTelefone(telCliente);

  const telCliente2 = document.getElementById('cliente_telefone2');
  if (telCliente2) aplicarMascaraTelefone(telCliente2);

  const telVend = document.getElementById('vend-telefone');
  if (telVend) aplicarMascaraTelefone(telVend);

  const telForn = document.getElementById('forn-telefone');
  if (telForn) aplicarMascaraTelefone(telForn);

  // Admin Modais Buttons
  const btnNovoMat = document.getElementById('btn-abrir-modal-novo-material');
  if (btnNovoMat) btnNovoMat.addEventListener('click', abrirModalNovoMaterial);

  const btnNovoForn = document.getElementById('btn-abrir-modal-novo-fornecedor');
  if (btnNovoForn) btnNovoForn.addEventListener('click', abrirModalNovoFornecedor);

  const btnNovaFaixa = document.getElementById('btn-abrir-modal-nova-faixa');
  if (btnNovaFaixa) btnNovaFaixa.addEventListener('click', abrirModalNovaFaixa);

  const btnNovoVend = document.getElementById('btn-novo-vendedor');
  if (btnNovoVend) btnNovoVend.addEventListener('click', abrirModalNovoVendedor);

  // Exportar CSV
  const btnCsv = document.getElementById('btn-exportar-csv');
  if (btnCsv) {
    btnCsv.addEventListener('click', () => {
      let url = '/api/orcamentos/exportar';
      if (state.adminAutenticado) {
        url += `?admin=1`;
        if (state.adminToken) url += `&admin_token=${encodeURIComponent(state.adminToken)}`;
        const filtroAdmin = document.getElementById('filtro-vendedor-admin')?.value || 'Todos';
        if (filtroAdmin !== 'Todos') {
          url += `&vendedor=${encodeURIComponent(filtroAdmin)}`;
        }
      } else {
        url += `?vendedor=${encodeURIComponent(state.vendedorAtivo || 'Comercial Interno')}`;
      }
      window.location.href = url;
    });
  }
}

function configurarBotoesRapidosQtd() {
  document.querySelectorAll('.btn-qty').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.btn-qty').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const inputQtd = document.getElementById('tiragem');
      if (inputQtd) {
        inputQtd.value = btn.getAttribute('data-qty');
        atualizarEstadoBotaoAdicionarItem();
        executarCalculoLive();
      }
    });
  });

  const inputQtd = document.getElementById('tiragem');
  if (inputQtd) {
    inputQtd.addEventListener('input', () => {
      const val = inputQtd.value;
      document.querySelectorAll('.btn-qty').forEach(btn => {
        btn.classList.toggle('active', btn.getAttribute('data-qty') === val);
      });
    });
  }
}

// ============================================================================
// Carregamento de Dados da API
// ============================================================================

async function carregarConfiguracoes() {
  try {
    const res = await fetch('/api/configuracoes?_t=' + Date.now(), { 
      headers: getAuthHeaders(),
      cache: 'no-store'
    });
    state.configuracoes = await res.json();

    const custoPre = state.configuracoes.custo_pre_impressao_modelo !== undefined && state.configuracoes.custo_pre_impressao_modelo !== null
      ? state.configuracoes.custo_pre_impressao_modelo : 10.0;
    const folga = state.configuracoes.folga_padrao_mm !== undefined && state.configuracoes.folga_padrao_mm !== null
      ? state.configuracoes.folga_padrao_mm : 10.0;

    // Atualizar legenda dinâmica da pré-impressão
    const hintPre = document.getElementById('hint-custo-pre-impressao');
    if (hintPre) {
      hintPre.textContent = `${formatarMoeda(custoPre)} por modelo (Pré-Impressão)`;
    }

    // Atualizar legendas de folga técnica nas dimensões
    const hintFolgaAlt = document.getElementById('hint-folga-altura');
    if (hintFolgaAlt) {
      hintFolgaAlt.textContent = `+${folga}mm de folga adicionada automaticamente`;
    }
    const hintFolgaLarg = document.getElementById('hint-folga-largura');
    if (hintFolgaLarg) {
      hintFolgaLarg.textContent = `+${folga}mm de folga adicionada automaticamente`;
    }

    // Atualizar labels de custos nos acabamentos
    const lblLam = document.getElementById('lbl-custo-laminacao');
    if (lblLam && state.configuracoes.custo_laminacao_m2 !== undefined) {
      lblLam.textContent = `${formatarMoeda(state.configuracoes.custo_laminacao_m2)} / m²`;
    }
    const lblVer = document.getElementById('lbl-custo-verniz');
    if (lblVer && state.configuracoes.custo_verniz_m2 !== undefined) {
      lblVer.textContent = `${formatarMoeda(state.configuracoes.custo_verniz_m2)} / m²`;
    }
    const lblHot = document.getElementById('lbl-custo-hot-stamping');
    if (lblHot && state.configuracoes.custo_hot_stamping_m2 !== undefined) {
      lblHot.textContent = `${formatarMoeda(state.configuracoes.custo_hot_stamping_m2)} / m²`;
    }
    const lblSeri = document.getElementById('lbl-custo-serigrafia');
    if (lblSeri && state.configuracoes.custo_serigrafia_m2 !== undefined) {
      lblSeri.textContent = `${formatarMoeda(state.configuracoes.custo_serigrafia_m2)} / m²`;
    }

    // Atualizar informações dinâmicas do limite máximo de metragem
    const maxCfg = state.configuracoes.limite_max_m2 !== undefined && state.configuracoes.limite_max_m2 !== null
      ? parseFloat(state.configuracoes.limite_max_m2) : 101.0;
    const headerHint = document.getElementById('admin-limites-header-hint');
    if (headerHint) {
      headerHint.textContent = `Configure a metragem mínima recomendada e a barreira máxima para orçamentos automáticos (acima de ${maxCfg.toFixed(1)} m² requer orçamento com o orçamentista).`;
    }
    const boxTitle = document.getElementById('admin-limite-max-box-title');
    if (boxTitle) {
      boxTitle.textContent = `Metragem Máxima Permitida (Barreira: ${maxCfg.toFixed(1)} m²)`;
    }
    const hintMax = document.getElementById('hint-cfg-limite-max');
    if (hintMax) {
      hintMax.textContent = `Configurado atual: ${maxCfg.toFixed(1)} m² · Dispara aviso de metragem máxima no simulador (salvamento e PDF permanecem liberados ao vendedor).`;
    }
  } catch (e) {
    console.error('Erro ao carregar configurações:', e);
  }
}

async function carregarSelectEstados() {
  const select = document.getElementById('estado_destino');
  if (!select) return;

  try {
    const res = await fetch('/api/icms-estados');
    const estados = await res.json();
    if (!Array.isArray(estados) || estados.length === 0) return;

    state.icmsEstados = estados;
    const valorAtual = select.value || 'PR';

    select.innerHTML = '';
    estados.forEach(est => {
      const opt = document.createElement('option');
      opt.value = est.uf;
      const isPR = est.uf === 'PR';
      const aliq = parseFloat(est.aliquota);
      const aliqStr = Number.isInteger(aliq) ? `${aliq}%` : `${aliq.toFixed(1)}%`;
      opt.textContent = isPR 
        ? `${est.uf} - ${est.nome} (Venda Interna - ${aliqStr} ICMS)` 
        : `${est.uf} - ${est.nome} (${aliqStr} ICMS)`;
      select.appendChild(opt);
    });

    if (valorAtual && estados.some(e => e.uf === valorAtual)) {
      select.value = valorAtual;
    } else {
      select.value = 'PR';
    }
    atualizarHintIcmsSelecionado();
  } catch (err) {
    console.error('Erro ao carregar lista de estados para o select:', err);
  }
}

function atualizarHintIcmsSelecionado() {
  const select = document.getElementById('estado_destino');
  const hintIcms = document.getElementById('hint-icms-aplicado');
  if (!select || !hintIcms) return;
  const uf = select.value || 'PR';
  const est = (state.icmsEstados || []).find(e => e.uf === uf);
  const aliq = est ? parseFloat(est.aliquota) : (uf === 'PR' ? 0 : 12);
  const aliqStr = Number.isInteger(aliq) ? `${aliq}%` : `${aliq.toFixed(1)}%`;
  hintIcms.textContent = uf === 'PR' 
    ? `Alíquota ICMS: ${aliqStr} (Venda Interna PR)` 
    : `Alíquota ICMS: ${aliqStr} (${uf} Interestadual)`;
}

async function carregarMateriais() {
  try {
    const res = await fetch('/api/materiais?_t=' + Date.now(), { cache: 'no-store' });
    const data = await res.json();
    state.materiais = data.materiais || [];
    state.fornecedores = data.fornecedores || [];

    const selectMat = document.getElementById('material_id');
    if (!selectMat) return;

    const valAtual = selectMat.value;
    selectMat.innerHTML = '<option value="">-- Selecione o Material --</option>';

    state.materiais.filter(m => m.ativo).forEach(m => {
      const opt = document.createElement('option');
      opt.value = m.id;
      opt.textContent = m.nome_amigavel ? `${m.nome} (${m.nome_amigavel})` : m.nome;
      selectMat.appendChild(opt);
    });

    if (valAtual && state.materiais.some(m => String(m.id) === String(valAtual))) {
      selectMat.value = valAtual;
    } else {
      selectMat.value = '';
    }
  } catch (e) {
    console.error('Erro ao carregar materiais:', e);
  }
}

async function carregarFornecedores() {
  try {
    const res = await fetch('/api/fornecedores?_t=' + Date.now(), { cache: 'no-store' });
    state.fornecedores = await res.json();
  } catch (e) {
    console.error('Erro ao carregar fornecedores:', e);
  }
}

async function carregarFaixasMaquina() {
  try {
    const res = await fetch('/api/faixas-maquina?_t=' + Date.now(), { cache: 'no-store' });
    state.faixasMaquina = await res.json();
  } catch (e) {
    console.error('Erro ao carregar faixas de máquina:', e);
  }
}

function atualizarVendedorAtivo(novoVendedor, salvarLocal = true) {
  if (!novoVendedor) return;
  state.vendedorAtivo = novoVendedor;
  if (salvarLocal) {
    localStorage.setItem('vetra_vendedor_ativo', novoVendedor);
  }

  const selectForm = document.getElementById('vendedor');
  if (selectForm && selectForm.value !== novoVendedor) {
    selectForm.value = novoVendedor;
  }

  const lblVend = document.getElementById('lbl-vendedor-ativo');
  if (lblVend) {
    lblVend.textContent = novoVendedor;
  }

  if (!state.adminAutenticado) {
    const tituloHist = document.getElementById('titulo-historico');
    if (tituloHist) {
      tituloHist.innerHTML = `Meus Orçamentos (Vendedor: <span id="lbl-vendedor-ativo">${novoVendedor}</span>)`;
    }
    carregarOrcamentos();
  }
}

async function carregarVendedores() {
  try {
    const res = await fetch('/api/vendedores');
    state.vendedores = await res.json();

    const selectVend = document.getElementById('vendedor');
    const filtroAdmin = document.getElementById('filtro-vendedor-admin');

    if (selectVend) selectVend.innerHTML = '';
    if (filtroAdmin) {
      filtroAdmin.innerHTML = '<option value="Todos">Todos os Vendedores (Panorama Geral)</option>';
    }

    state.vendedores.forEach(v => {
      // 1. Formulário de orçamento
      if (selectVend) {
        const opt = document.createElement('option');
        opt.value = v.nome;
        opt.textContent = v.nome;
        selectVend.appendChild(opt);
      }
      // 2. Seletor do modal de login
      if (selectLoginVend) {
        const optL = document.createElement('option');
        optL.value = v.nome;
        optL.textContent = v.nome;
        selectLoginVend.appendChild(optL);
      }
      // 3. Filtro de vendedor no modo administrador
      if (filtroAdmin) {
        const optA = document.createElement('option');
        optA.value = v.nome;
        optA.textContent = v.nome;
        filtroAdmin.appendChild(optA);
      }
    });

    // Se estiver logado como vendedor, travar select do formulário
    if (state.perfilAtivo === 'vendedor' && state.usuarioLogado?.nome) {
      if (selectVend) {
        selectVend.value = state.usuarioLogado.nome;
        selectVend.disabled = true;
      }
      if (selectLoginVend) {
        selectLoginVend.value = state.usuarioLogado.nome;
      }
    } else if (state.vendedorAtivo && selectLoginVend) {
      selectLoginVend.value = state.vendedorAtivo;
    }
  } catch (e) {
    console.error('Erro ao carregar vendedores:', e);
  }
}

async function carregarOrcamentos() {
  try {
    const busca = document.getElementById('filtro-busca')?.value || '';
    const status = document.getElementById('filtro-status')?.value || 'Todos';

    let url = `/api/orcamentos?q=${encodeURIComponent(busca)}&_t=${Date.now()}`;
    if (status !== 'Todos') url += `&status=${encodeURIComponent(status)}`;

    if (state.adminAutenticado) {
      url += `&admin=1`;
      if (state.adminToken) url += `&admin_token=${encodeURIComponent(state.adminToken)}`;
      const filtroAdmin = document.getElementById('filtro-vendedor-admin')?.value || 'Todos';
      if (filtroAdmin !== 'Todos') {
        url += `&vendedor=${encodeURIComponent(filtroAdmin)}`;
      }
    } else {
      const vendAtivo = state.vendedorAtivo || 'Comercial Interno';
      url += `&vendedor=${encodeURIComponent(vendAtivo)}`;
    }

    const res = await fetch(url, {
      headers: getAuthHeaders(),
      cache: 'no-store'
    });
    const dados = await res.json();
    state.orcamentos = Array.isArray(dados) ? dados : [];

    const badge = document.getElementById('badge-total-orcamentos');
    if (badge) badge.textContent = Array.isArray(state.orcamentos) ? state.orcamentos.length : 0;

    // Atualizar título do histórico
    const tituloHist = document.getElementById('titulo-historico');
    const subtituloHist = document.getElementById('subtitulo-historico');
    const lblVend = document.getElementById('lbl-vendedor-ativo');

    if (lblVend) lblVend.textContent = state.vendedorAtivo || 'Não definido';

    if (tituloHist) {
      if (state.adminAutenticado) {
        const filtroAdmin = document.getElementById('filtro-vendedor-admin')?.value || 'Todos';
        if (filtroAdmin === 'Todos') {
          tituloHist.innerHTML = 'Orçamentos da Empresa (Modo Administrador - Panorama Geral)';
          if (subtituloHist) subtituloHist.textContent = 'Visualizando todos os orçamentos emitidos por todos os vendedores';
        } else {
          tituloHist.innerHTML = `Orçamentos Filtrados (Vendedor: <span id="lbl-vendedor-ativo">${filtroAdmin}</span>)`;
          if (subtituloHist) subtituloHist.textContent = `Visualização administrativa dos orçamentos de ${filtroAdmin}`;
        }
      } else {
        tituloHist.innerHTML = `Meus Orçamentos (Vendedor: <span id="lbl-vendedor-ativo">${state.vendedorAtivo || 'Comercial Interno'}</span>)`;
        if (subtituloHist) subtituloHist.textContent = `Visualizando apenas os orçamentos de ${state.vendedorAtivo || 'Comercial Interno'} salvos neste terminal`;
      }
    }

    renderizarTabelaOrcamentos();
  } catch (e) {
    console.error('Erro ao carregar orçamentos:', e);
  }
}

// ============================================================================
// Execução do Cálculo em Tempo Real (Fiel à Planilha)
// ============================================================================

function resetarResultadosCalculo() {
  state.ultimoCalculo = null;
  const bannerLim = document.getElementById('banner-aviso-limite');
  if (bannerLim) bannerLim.style.display = 'none';

  const elBarreira = document.getElementById('aviso-barreira-metragem');
  if (elBarreira) elBarreira.style.display = 'none';
  const cardVenc = document.getElementById('card-vencedor');
  if (cardVenc) cardVenc.classList.remove('card-vencedor-bloqueado');

  const elVencNome = document.getElementById('res-vencedor-nome');
  const elValTotal = document.getElementById('res-valor-total');
  const elValRotulo = document.getElementById('res-valor-rotulo');
  const elVencMat = document.getElementById('res-vencedor-mat-m2');
  const elVencTot = document.getElementById('res-vencedor-total-m2');

  if (elVencNome) elVencNome.textContent = 'Aguardando especificações...';
  if (elValTotal) elValTotal.textContent = 'R$ 0,00';
  if (elValRotulo) elValRotulo.textContent = 'R$ 0,000 / un';
  if (elVencMat) elVencMat.textContent = 'R$ 0,00/m²';
  if (elVencTot) elVencTot.textContent = 'R$ 0,00/m²';

  const elSubtotal = document.getElementById('res-breakdown-subtotal');
  const elUfAliq = document.getElementById('res-breakdown-uf-aliq');
  const elIcms = document.getElementById('res-breakdown-icms');
  const elFrete = document.getElementById('res-breakdown-frete');
  const boxCa = document.getElementById('res-breakdown-box-ca');
  if (elSubtotal) elSubtotal.textContent = 'R$ 0,00';
  if (elUfAliq) elUfAliq.textContent = 'PR 0%';
  if (elIcms) elIcms.textContent = 'R$ 0,00';
  if (elFrete) elFrete.textContent = 'R$ 0,00';
  if (boxCa) boxCa.style.display = 'none';

  const elAreaUnit = document.getElementById('res-area-unitaria');
  const elDimFolga = document.getElementById('res-dimensoes-folga');
  const elAreaTot = document.getElementById('res-area-total');
  const elTiragemRes = document.getElementById('res-tiragem-resumo');
  const elCustoMaq = document.getElementById('res-custo-maquina');
  const elFaixaMaq = document.getElementById('res-faixa-maquina');
  const elCustoAcab = document.getElementById('res-custo-acabamentos');
  const elPreImp = document.getElementById('res-pre-impressao');
  const elQtdMod = document.getElementById('res-qtd-modelos-texto');

  const folga = (state.configuracoes && state.configuracoes.folga_padrao_mm !== undefined && state.configuracoes.folga_padrao_mm !== null) ? state.configuracoes.folga_padrao_mm : 10;
  const custoPre = (state.configuracoes && state.configuracoes.custo_pre_impressao_modelo !== undefined && state.configuracoes.custo_pre_impressao_modelo !== null) ? state.configuracoes.custo_pre_impressao_modelo : 10;

  if (elAreaUnit) elAreaUnit.textContent = '0,0000 m²';
  if (elDimFolga) elDimFolga.textContent = `(0 × 0 mm c/ +${folga}mm)`;
  if (elAreaTot) elAreaTot.textContent = '0,00 m²';
  if (elTiragemRes) elTiragemRes.textContent = '0 rótulos';
  if (elCustoMaq) elCustoMaq.textContent = 'R$ 0,00 / m²';
  if (elFaixaMaq) elFaixaMaq.textContent = 'Metragem: 0 m²';
  if (elCustoAcab) elCustoAcab.textContent = 'R$ 0,00 / m²';
  if (elPreImp) elPreImp.textContent = 'R$ 0,00';
  if (elQtdMod) elQtdMod.textContent = `0 artes (${formatarMoeda(custoPre)}/un)`;

  // Restaurar labels dos acabamentos para os valores configurados
  if (state.configuracoes) {
    const lblLam = document.getElementById('lbl-custo-laminacao');
    const lblVer = document.getElementById('lbl-custo-verniz');
    const lblHot = document.getElementById('lbl-custo-hot-stamping');
    const lblSeri = document.getElementById('lbl-custo-serigrafia');
    if (lblLam && state.configuracoes.custo_laminacao_m2 !== undefined) lblLam.textContent = `${formatarMoeda(state.configuracoes.custo_laminacao_m2)} / m²`;
    if (lblVer && state.configuracoes.custo_verniz_m2 !== undefined) lblVer.textContent = `${formatarMoeda(state.configuracoes.custo_verniz_m2)} / m²`;
    if (lblHot && state.configuracoes.custo_hot_stamping_m2 !== undefined) lblHot.textContent = `${formatarMoeda(state.configuracoes.custo_hot_stamping_m2)} / m²`;
    if (lblSeri && state.configuracoes.custo_serigrafia_m2 !== undefined) lblSeri.textContent = `${formatarMoeda(state.configuracoes.custo_serigrafia_m2)} / m²`;
  }

  atualizarHintIcmsSelecionado();

  const tbody = document.getElementById('lista-comparativo-body');
  if (tbody) {
    tbody.innerHTML = '<tr><td colspan="5" class="text-center" style="padding: 24px; color: var(--color-text-muted);">Selecione o material e preencha as especificações para calcular a cotação</td></tr>';
  }
}

// ============================================================================
// Gerenciamento de Múltiplos Itens no Mesmo Orçamento (Botão "+")
// ============================================================================

let contadorItensAdicionaisUid = 0;

/**
 * Verifica se todos os campos obrigatórios do cabeçalho do cliente e do item base
 * (e também de eventuais itens adicionais já abertos) estão preenchidos antes de liberar o botão "+".
 */
function verificarPreRequisitosNovoItem() {
  const clienteNome = (document.getElementById('cliente_nome')?.value || '').trim();
  if (!clienteNome) {
    return {
      valido: false,
      mensagem: 'Preencha o Nome do Cliente / Empresa no cabeçalho antes de adicionar um novo item.',
      campo: document.getElementById('cliente_nome')
    };
  }

  const clienteContato = (document.getElementById('cliente_contato')?.value || '').trim();
  if (!clienteContato) {
    return {
      valido: false,
      mensagem: 'Preencha o Nome do Comprador / Contato no cabeçalho antes de adicionar um novo item.',
      campo: document.getElementById('cliente_contato')
    };
  }

  const clienteTel = (document.getElementById('cliente_telefone')?.value || '').trim();
  if (!clienteTel) {
    return {
      valido: false,
      mensagem: 'Preencha o Telefone / WhatsApp no cabeçalho antes de adicionar um novo item.',
      campo: document.getElementById('cliente_telefone')
    };
  }

  const vendedor = (document.getElementById('vendedor')?.value || '').trim();
  if (!vendedor) {
    return {
      valido: false,
      mensagem: 'Selecione o Vendedor Responsável no cabeçalho antes de adicionar um novo item.',
      campo: document.getElementById('vendedor')
    };
  }

  const descricaoBase = (document.getElementById('descricao_produto')?.value || '').trim();
  if (!descricaoBase) {
    return {
      valido: false,
      mensagem: 'Preencha a Descrição do Rótulo / Etiqueta do item base antes de adicionar um novo item.',
      campo: document.getElementById('descricao_produto')
    };
  }

  const materialId = parseInt(document.getElementById('material_id')?.value) || 0;
  if (materialId <= 0) {
    return {
      valido: false,
      mensagem: 'Selecione o Material do item base antes de adicionar um novo item.',
      campo: document.getElementById('material_id')
    };
  }

  const alturaBase = parseFloat(document.getElementById('altura_mm')?.value) || 0;
  if (alturaBase <= 0) {
    return {
      valido: false,
      mensagem: 'Informe a Altura (mm) do item base antes de adicionar um novo item.',
      campo: document.getElementById('altura_mm')
    };
  }

  const larguraBase = parseFloat(document.getElementById('largura_mm')?.value) || 0;
  if (larguraBase <= 0) {
    return {
      valido: false,
      mensagem: 'Informe a Largura (mm) do item base antes de adicionar um novo item.',
      campo: document.getElementById('largura_mm')
    };
  }

  const qtdModelosBase = parseInt(document.getElementById('qtd_modelos')?.value) || 0;
  if (qtdModelosBase <= 0) {
    return {
      valido: false,
      mensagem: 'Informe a Quantidade de Modelos / Artes do item base antes de adicionar um novo item.',
      campo: document.getElementById('qtd_modelos')
    };
  }

  const tiragemBase = parseInt(document.getElementById('tiragem')?.value) || 0;
  if (tiragemBase <= 0) {
    return {
      valido: false,
      mensagem: 'Informe a Tiragem (Quantidade de Rótulos) do item base antes de adicionar um novo item.',
      campo: document.getElementById('tiragem')
    };
  }

  const pistasBase = parseInt(document.getElementById('pistas')?.value) || 0;
  if (pistasBase < 1 || pistasBase > 10) {
    return {
      valido: false,
      mensagem: 'Selecione a Quantidade de Pistas do item base antes de adicionar um novo item.',
      campo: document.getElementById('pistas')
    };
  }

  // Caso já existam itens adicionais abertos, exigir que estejam preenchidos antes de liberar mais um
  const cardsAdicionais = document.querySelectorAll('#container-itens-adicionais .card-item-adicional');
  for (let i = 0; i < cardsAdicionais.length; i++) {
    const card = cardsAdicionais[i];
    const numIt = String(i + 2).padStart(2, '0');
    const inpDesc = card.querySelector('.item-adic-descricao');
    const inpAlt = card.querySelector('.item-adic-altura');
    const inpLarg = card.querySelector('.item-adic-largura');
    const inpMod = card.querySelector('.item-adic-modelos');
    const inpTir = card.querySelector('.item-adic-tiragem');

    if (!(inpDesc?.value || '').trim()) {
      return {
        valido: false,
        mensagem: `Preencha a Descrição do Rótulo do Item ${numIt} antes de adicionar outro item.`,
        campo: inpDesc
      };
    }
    if ((parseFloat(inpAlt?.value) || 0) <= 0) {
      return {
        valido: false,
        mensagem: `Informe a Altura (mm) do Item ${numIt} antes de adicionar outro item.`,
        campo: inpAlt
      };
    }
    if ((parseFloat(inpLarg?.value) || 0) <= 0) {
      return {
        valido: false,
        mensagem: `Informe a Largura (mm) do Item ${numIt} antes de adicionar outro item.`,
        campo: inpLarg
      };
    }
    if ((parseInt(inpMod?.value) || 0) <= 0) {
      return {
        valido: false,
        mensagem: `Informe a Quantidade de Modelos do Item ${numIt} antes de adicionar outro item.`,
        campo: inpMod
      };
    }
    if ((parseInt(inpTir?.value) || 0) <= 0) {
      return {
        valido: false,
        mensagem: `Informe a Tiragem do Item ${numIt} antes de adicionar outro item.`,
        campo: inpTir
      };
    }
  }

  return { valido: true, mensagem: '', campo: null };
}

function atualizarEstadoBotaoAdicionarItem() {
  const btn = document.getElementById('btn-adicionar-item-orcamento');
  const hint = document.getElementById('hint-adicionar-item-orcamento');
  if (!btn) return;

  const check = verificarPreRequisitosNovoItem();
  if (check.valido) {
    btn.disabled = false;
    btn.classList.remove('btn-disabled');
    btn.title = 'Adicionar mais um item neste mesmo orçamento (mesmo material)';
    if (hint) {
      hint.style.display = 'none';
    }
  } else {
    btn.disabled = true;
    btn.classList.add('btn-disabled');
    btn.title = check.mensagem;
    if (hint) {
      hint.style.display = 'block';
      hint.textContent = check.mensagem;
    }
  }
}

window.adicionarItemAdicional = function(dadosIniciais = null) {
  const container = document.getElementById('container-itens-adicionais');
  if (!container) return;

  if (!dadosIniciais) {
    const check = verificarPreRequisitosNovoItem();
    if (!check.valido) {
      mostrarToast(check.mensagem, 'error');
      if (check.campo && typeof check.campo.focus === 'function') {
        check.campo.focus();
      }
      atualizarEstadoBotaoAdicionarItem();
      return;
    }
  }

  contadorItensAdicionaisUid++;
  const uid = `it_adic_${contadorItensAdicionaisUid}`;
  const cardsAtuais = container.querySelectorAll('.card-item-adicional');
  const numItem = cardsAtuais.length + 2; // Item 02, 03, ...

  const d = dadosIniciais || {};
  const descVal = (d.descricao_produto || '').replace(/"/g, '&quot;');
  const altVal = d.altura_mm != null ? d.altura_mm : 0;
  const largVal = d.largura_mm != null ? d.largura_mm : 0;
  const modVal = d.qtd_modelos != null ? d.qtd_modelos : 1;
  const tirVal = d.tiragem != null ? d.tiragem : 0;
  const pistasVal = d.pistas != null && d.pistas >= 1 ? d.pistas : 1;
  const roloVal = (d.quantidade_por_rolo && d.quantidade_por_rolo > 0) ? d.quantidade_por_rolo : '';
  const lamChk = d.laminacao ? 'checked' : '';
  const verChk = d.verniz ? 'checked' : '';
  const hotChk = d.hot_stamping ? 'checked' : '';
  const serChk = d.serigrafia ? 'checked' : '';

  const lblLamTxt = document.getElementById('lbl-custo-laminacao')?.textContent || 'R$ 2,80 / m²';
  const lblVerTxt = document.getElementById('lbl-custo-verniz')?.textContent || 'R$ 2,05 / m²';
  const lblHotTxt = document.getElementById('lbl-custo-hot-stamping')?.textContent || 'R$ 11,30 / m²';
  const lblSerTxt = document.getElementById('lbl-custo-serigrafia')?.textContent || 'R$ 2,05 / m²';

  let optsPistas = '';
  for (let p = 1; p <= 10; p++) {
    const sel = p === parseInt(pistasVal) ? 'selected' : '';
    optsPistas += `<option value="${p}" ${sel}>${p} ${p === 1 ? 'Pista' : 'Pistas'}</option>`;
  }

  const fieldset = document.createElement('fieldset');
  fieldset.className = 'form-section card-item-adicional';
  fieldset.id = `card-${uid}`;
  fieldset.setAttribute('data-item-uid', uid);

  fieldset.innerHTML = `
    <div class="card-item-adicional-header">
      <div class="card-item-adicional-titulo">
        ${UI_ICONS.layers}
        <span class="lbl-titulo-item-adicional">Item ${String(numItem).padStart(2, '0')} (Mesmo Substrato)</span>
        <span class="badge-metragem-item" id="badge-area-${uid}">0,00 m²</span>
      </div>
      <button type="button" class="btn-remover-item-adicional" onclick="window.removerItemAdicional('${uid}')" title="Remover este item do orçamento">
        ${UI_ICONS.trash} Remover Item
      </button>
    </div>

    <div class="form-row">
      <div class="form-group flex-1">
        <label>Descrição do Rótulo / Etiqueta (Item ${String(numItem).padStart(2, '0')}) *</label>
        <input type="text" class="item-adic-descricao" value="${descVal}" placeholder="Ex: Rótulo Verso / Segundo Sabor">
      </div>
    </div>

    <div class="form-row mt-2">
      <div class="form-group flex-1">
        <label>Altura do Rótulo (mm) *</label>
        <input type="number" class="item-adic-altura" min="0" max="2000" step="1" value="${altVal}" placeholder="0">
      </div>
      <div class="form-group flex-1">
        <label>Largura do Rótulo (mm) *</label>
        <input type="number" class="item-adic-largura" min="0" max="2000" step="1" value="${largVal}" placeholder="0">
      </div>
      <div class="form-group flex-1">
        <label>Qtd. de Modelos / Artes *</label>
        <input type="number" class="item-adic-modelos" min="1" max="100" step="1" value="${modVal}" placeholder="1">
      </div>
    </div>

    <div class="form-group mt-2">
      <label>Tiragem (Quantidade de Rótulos) *</label>
      <div class="quantidade-input-container">
        <input type="number" class="item-adic-tiragem" min="0" max="10000000" step="100" value="${tirVal}" placeholder="0">
        <div class="quick-qty-buttons">
          <button type="button" class="btn-qty" onclick="window.selecionarQtdRapidaItemAdicional('${uid}', 1000)">1k</button>
          <button type="button" class="btn-qty" onclick="window.selecionarQtdRapidaItemAdicional('${uid}', 2500)">2.5k</button>
          <button type="button" class="btn-qty" onclick="window.selecionarQtdRapidaItemAdicional('${uid}', 5000)">5k</button>
          <button type="button" class="btn-qty" onclick="window.selecionarQtdRapidaItemAdicional('${uid}', 6000)">6k</button>
          <button type="button" class="btn-qty" onclick="window.selecionarQtdRapidaItemAdicional('${uid}', 10000)">10k</button>
          <button type="button" class="btn-qty" onclick="window.selecionarQtdRapidaItemAdicional('${uid}', 25000)">25k</button>
          <button type="button" class="btn-qty" onclick="window.selecionarQtdRapidaItemAdicional('${uid}', 50000)">50k</button>
        </div>
      </div>
    </div>

    <div class="form-row mt-2">
      <div class="form-group flex-1">
        <label>Quantidade de Pistas (1 a 10) *</label>
        <select class="item-adic-pistas">
          ${optsPistas}
        </select>
      </div>
      <div class="form-group flex-1">
        <label>Quantidade por Rolo</label>
        <input type="number" class="item-adic-rolo" min="0" step="1" value="${roloVal}" placeholder="Ex: 1000">
      </div>
    </div>

    <div class="mt-2">
      <label style="display:block; font-size:0.82rem; font-weight:600; color:var(--text-main); margin-bottom:0.4rem;">Acabamentos Complementares deste Item</label>
      <div class="checkbox-cards-grid">
        <label class="checkbox-card">
          <input type="checkbox" class="item-adic-lam" ${lamChk}>
          <div class="checkbox-card-content">
            <span class="chk-title">Laminação</span>
            <span class="chk-desc lbl-item-custo-lam">${lblLamTxt}</span>
          </div>
        </label>
        <label class="checkbox-card">
          <input type="checkbox" class="item-adic-ver" ${verChk}>
          <div class="checkbox-card-content">
            <span class="chk-title">Verniz</span>
            <span class="chk-desc lbl-item-custo-ver">${lblVerTxt}</span>
          </div>
        </label>
        <label class="checkbox-card">
          <input type="checkbox" class="item-adic-hot" ${hotChk}>
          <div class="checkbox-card-content">
            <span class="chk-title">Hot Stamping</span>
            <span class="chk-desc lbl-item-custo-hot">${lblHotTxt}</span>
          </div>
        </label>
        <label class="checkbox-card">
          <input type="checkbox" class="item-adic-ser" ${serChk}>
          <div class="checkbox-card-content">
            <span class="chk-title">Serigrafia</span>
            <span class="chk-desc lbl-item-custo-ser">${lblSerTxt}</span>
          </div>
        </label>
      </div>
    </div>
  `;

  container.appendChild(fieldset);
  atualizarEstadoBotaoAdicionarItem();
  if (!dadosIniciais) {
    state.orcamentoModificado = true;
    state.orcamentoSalvo = false;
    fieldset.querySelector('.item-adic-descricao')?.focus();
    executarCalculoLive();
  }
};

window.removerItemAdicional = function(uid) {
  const card = document.getElementById(`card-${uid}`);
  if (card) {
    card.remove();
    renumerarItensAdicionais();
    atualizarEstadoBotaoAdicionarItem();
    state.orcamentoModificado = true;
    state.orcamentoSalvo = false;
    executarCalculoLive();
  }
};

window.selecionarQtdRapidaItemAdicional = function(uid, qtd) {
  const card = document.getElementById(`card-${uid}`);
  if (!card) return;
  const inp = card.querySelector('.item-adic-tiragem');
  if (inp) {
    inp.value = qtd;
    atualizarEstadoBotaoAdicionarItem();
    state.orcamentoModificado = true;
    state.orcamentoSalvo = false;
    executarCalculoLive();
  }
};

function renumerarItensAdicionais() {
  const cards = document.querySelectorAll('#container-itens-adicionais .card-item-adicional');
  cards.forEach((card, idx) => {
    const numItem = idx + 2;
    const strNum = String(numItem).padStart(2, '0');
    const titulo = card.querySelector('.lbl-titulo-item-adicional');
    if (titulo) titulo.textContent = `Item ${strNum} (Mesmo Substrato)`;
  });
}

function coletarTodosItensDoFormulario(apenasValidos = true) {
  const desc1 = document.getElementById('descricao_produto')?.value.trim() || 'Rótulo Personalizado';
  const tir1 = parseInt(document.getElementById('tiragem')?.value) || 0;
  const alt1 = parseFloat(document.getElementById('altura_mm')?.value) || 0;
  const larg1 = parseFloat(document.getElementById('largura_mm')?.value) || 0;
  const mod1 = parseInt(document.getElementById('qtd_modelos')?.value) || 1;
  const pistas1 = parseInt(document.getElementById('pistas')?.value) || 1;
  const rolo1 = parseInt(document.getElementById('quantidade_por_rolo')?.value) || 0;
  const lam1 = document.getElementById('chk_laminacao')?.checked || false;
  const ver1 = document.getElementById('chk_verniz')?.checked || false;
  const hot1 = document.getElementById('chk_hot_stamping')?.checked || false;
  const ser1 = document.getElementById('chk_serigrafia')?.checked || false;

  const itens = [{
    numero_item: 1,
    descricao_produto: desc1,
    tiragem: tir1,
    altura_mm: alt1,
    largura_mm: larg1,
    qtd_modelos: mod1 > 0 ? mod1 : 1,
    pistas: pistas1,
    quantidade_por_rolo: rolo1,
    laminacao: lam1,
    verniz: ver1,
    hot_stamping: hot1,
    serigrafia: ser1
  }];

  const cards = document.querySelectorAll('#container-itens-adicionais .card-item-adicional');
  cards.forEach((card, idx) => {
    const numItem = idx + 2;
    const uid = card.getAttribute('data-item-uid');
    const desc = card.querySelector('.item-adic-descricao')?.value.trim() || `Rótulo Item ${String(numItem).padStart(2, '0')}`;
    const alt = parseFloat(card.querySelector('.item-adic-altura')?.value) || 0;
    const larg = parseFloat(card.querySelector('.item-adic-largura')?.value) || 0;
    const mod = parseInt(card.querySelector('.item-adic-modelos')?.value) || 1;
    const tir = parseInt(card.querySelector('.item-adic-tiragem')?.value) || 0;
    const pistas = parseInt(card.querySelector('.item-adic-pistas')?.value) || 1;
    const rolo = parseInt(card.querySelector('.item-adic-rolo')?.value) || 0;
    const lam = card.querySelector('.item-adic-lam')?.checked || false;
    const ver = card.querySelector('.item-adic-ver')?.checked || false;
    const hot = card.querySelector('.item-adic-hot')?.checked || false;
    const ser = card.querySelector('.item-adic-ser')?.checked || false;

    if (!apenasValidos || (alt > 0 && larg > 0 && tir > 0)) {
      itens.push({
        uid: uid,
        numero_item: numItem,
        descricao_produto: desc,
        tiragem: tir,
        altura_mm: alt,
        largura_mm: larg,
        qtd_modelos: mod > 0 ? mod : 1,
        pistas: pistas,
        quantidade_por_rolo: rolo,
        laminacao: lam,
        verniz: ver,
        hot_stamping: hot,
        serigrafia: ser
      });
    } else if (apenasValidos) {
      const badge = document.getElementById(`badge-area-${uid}`);
      if (badge) badge.textContent = 'Preencha medidas e tiragem';
    }
  });

  return itens;
}

async function executarCalculoLive() {
  const matId = parseInt(document.getElementById('material_id')?.value) || 0;
  const tiragem = parseInt(document.getElementById('tiragem')?.value) || 0;
  const altura = parseFloat(document.getElementById('altura_mm')?.value) || 0;
  const largura = parseFloat(document.getElementById('largura_mm')?.value) || 0;
  const qtdModelos = parseInt(document.getElementById('qtd_modelos')?.value) || 0;
  const pistas = parseInt(document.getElementById('pistas')?.value) || 1;
  const quantidadePorRolo = parseInt(document.getElementById('quantidade_por_rolo')?.value) || 0;

  const chkLam = document.getElementById('chk_laminacao')?.checked || false;
  const chkVer = document.getElementById('chk_verniz')?.checked || false;
  const chkHot = document.getElementById('chk_hot_stamping')?.checked || false;
  const chkSeri = document.getElementById('chk_serigrafia')?.checked || false;

  const estadoDestino = document.getElementById('estado_destino')?.value || 'PR';
  const valorFrete = parseFloat(document.getElementById('valor_frete')?.value) || 0;
  const comissaoAgencia = parseFloat(document.getElementById('comissao_agencia')?.value) || 0;

  if (matId <= 0 || altura <= 0 || largura <= 0 || tiragem <= 0) {
    resetarResultadosCalculo();
    return;
  }

  const todosItens = coletarTodosItensDoFormulario(true);

  const payload = {
    material_id: matId,
    tiragem: tiragem,
    altura_mm: altura,
    largura_mm: largura,
    qtd_modelos: qtdModelos,
    pistas: pistas,
    quantidade_por_rolo: quantidadePorRolo,
    laminacao: chkLam,
    verniz: chkVer,
    hot_stamping: chkHot,
    serigrafia: chkSeri,
    itens: todosItens,
    estado_destino: estadoDestino,
    valor_frete: valorFrete,
    comissao_agencia: comissaoAgencia
  };

  try {
    const res = await fetch('/api/calcular', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    if (!data.sucesso) {
      console.warn('Erro retornado no cálculo:', data.erro);
      return;
    }

    state.ultimoCalculo = data;
    renderizarResultadosComerciais(data);
  } catch (e) {
    console.error('Erro ao executar cálculo live:', e);
  }
}

function renderizarResultadosComerciais(calc) {
  // 0. Alerta Comercial de Limites de Metragem
  const bannerLim = document.getElementById('banner-aviso-limite');
  const textoLim = document.getElementById('texto-aviso-limite');
  if (bannerLim && textoLim) {
    if (calc.aviso_limite) {
      textoLim.textContent = calc.aviso_limite;
      bannerLim.style.display = 'block';
    } else {
      bannerLim.style.display = 'none';
    }
  }

  // Atualizar hint do ICMS no formulário
  const hintIcms = document.getElementById('hint-icms-aplicado');
  if (hintIcms) {
    const aliq = calc.aliquota_icms != null ? calc.aliquota_icms : 0;
    const uf = calc.estado_destino || 'PR';
    hintIcms.textContent = uf === 'PR' 
      ? `Alíquota ICMS: ${aliq}% (Venda Interna PR)` 
      : `Alíquota ICMS: ${aliq}% (${uf} Interestadual)`;
  }

  // Atualizar labels dos acabamentos com os valores unitários da faixa ativa (Item 01 + todos os itens adicionais)
  if (calc.tabela_faixa_atual) {
    const lamStr = `${formatarMoeda(calc.tabela_faixa_atual.laminacao_m2)} / m²`;
    const verStr = `${formatarMoeda(calc.tabela_faixa_atual.verniz_m2)} / m²`;
    const hotStr = `${formatarMoeda(calc.tabela_faixa_atual.hot_stamping_m2)} / m²`;
    const seriStr = `${formatarMoeda(calc.tabela_faixa_atual.serigrafia_m2)} / m²`;

    const lblLam = document.getElementById('lbl-custo-laminacao');
    const lblVer = document.getElementById('lbl-custo-verniz');
    const lblHot = document.getElementById('lbl-custo-hot-stamping');
    const lblSeri = document.getElementById('lbl-custo-serigrafia');
    if (lblLam) lblLam.textContent = lamStr;
    if (lblVer) lblVer.textContent = verStr;
    if (lblHot) lblHot.textContent = hotStr;
    if (lblSeri) lblSeri.textContent = seriStr;

    document.querySelectorAll('.lbl-item-custo-lam').forEach(el => { el.textContent = lamStr; });
    document.querySelectorAll('.lbl-item-custo-ver').forEach(el => { el.textContent = verStr; });
    document.querySelectorAll('.lbl-item-custo-hot').forEach(el => { el.textContent = hotStr; });
    document.querySelectorAll('.lbl-item-custo-ser').forEach(el => { el.textContent = seriStr; });
  }

  // Atualizar badge de metragem individual e labels de acabamento nos cards dos itens adicionais
  if (Array.isArray(calc.itens)) {
    const cardsAdic = document.querySelectorAll('#container-itens-adicionais .card-item-adicional');
    cardsAdic.forEach((card, idx) => {
      const uid = card.getAttribute('data-item-uid');
      const badge = document.getElementById(`badge-area-${uid}`);
      const itemCalc = calc.itens[idx + 1];
      if (badge && itemCalc) {
        badge.textContent = `${formatarNumero(itemCalc.area_total_m2, 2)} m² (${formatarNumero(itemCalc.tiragem, 0)} rótulos)`;
      }
      if (itemCalc && itemCalc.tabela_acabamentos_item) {
        const tbIt = itemCalc.tabela_acabamentos_item;
        const lLam = card.querySelector('.lbl-item-custo-lam');
        const lVer = card.querySelector('.lbl-item-custo-ver');
        const lHot = card.querySelector('.lbl-item-custo-hot');
        const lSer = card.querySelector('.lbl-item-custo-ser');
        if (lLam) lLam.textContent = `${formatarMoeda(tbIt.laminacao_m2)} / m²`;
        if (lVer) lVer.textContent = `${formatarMoeda(tbIt.verniz_m2)} / m²`;
        if (lHot) lHot.textContent = `${formatarMoeda(tbIt.hot_stamping_m2)} / m²`;
        if (lSer) lSer.textContent = `${formatarMoeda(tbIt.serigrafia_m2)} / m²`;
      }
    });
  }

  // 1. Card do Orçamento Recomendado
  const cardVencedor = document.getElementById('card-vencedor');
  const avisoBarreiraEl = document.getElementById('aviso-barreira-metragem');
  const txtAvisoBarreira = document.getElementById('texto-aviso-barreira');
  const badgeStatusTitulo = document.getElementById('res-badge-status-titulo');

  const btnSalvar = document.getElementById('btn-salvar-orcamento');
  const btnAtualizar = document.getElementById('btn-atualizar-orcamento');
  const btnBaixarPdf = document.getElementById('btn-baixar-pdf-simulador');
  const btnWhats = document.getElementById('btn-copiar-whatsapp');

  const elVencNome = document.getElementById('res-vencedor-nome');
  const elValTotal = document.getElementById('res-valor-total');
  const elValRotulo = document.getElementById('res-valor-rotulo');
  const elVencMat = document.getElementById('res-vencedor-mat-m2');
  const elVencTot = document.getElementById('res-vencedor-total-m2');

  const elSubtotal = document.getElementById('res-breakdown-subtotal');
  const elUfAliq = document.getElementById('res-breakdown-uf-aliq');
  const elIcms = document.getElementById('res-breakdown-icms');
  const elFrete = document.getElementById('res-breakdown-frete');
  const boxFixoMaq = document.getElementById('res-breakdown-box-maquina-fixa');
  const elFixoMaq = document.getElementById('res-breakdown-maquina-fixa');
  const boxCa = document.getElementById('res-breakdown-box-ca');
  const elCaPerc = document.getElementById('res-breakdown-ca-perc');
  const elCaVal = document.getElementById('res-breakdown-ca-val');

  const recomendado = calc.recomendado || calc.vencedor;
  if (recomendado) {
    if (elVencNome) elVencNome.textContent = recomendado.fornecedor_nome;
    if (elValTotal) elValTotal.textContent = formatarMoeda(recomendado.valor_total);
    if (elValRotulo) elValRotulo.textContent = `${formatarMoeda(recomendado.valor_por_rotulo, 3)} / un`;
    if (elVencMat) elVencMat.textContent = `${formatarMoeda(recomendado.preco_material_m2)}/m²`;
    if (elVencTot) elVencTot.textContent = `${formatarMoeda(recomendado.custo_total_m2)}/m²`;

    if (elSubtotal) elSubtotal.textContent = formatarMoeda(recomendado.subtotal_produtos || calc.subtotal_produtos || 0);
    if (elUfAliq) elUfAliq.textContent = `${calc.estado_destino || 'PR'} ${calc.aliquota_icms || 0}%`;
    if (elIcms) elIcms.textContent = formatarMoeda(recomendado.valor_icms || calc.valor_icms || 0);
    if (elFrete) elFrete.textContent = formatarMoeda(calc.valor_frete || 0);
    if (boxCa && elCaPerc && elCaVal) {
      const caPerc = parseFloat(calc.comissao_agencia) || 0;
      const caValor = parseFloat(recomendado.valor_comissao_agencia ?? calc.valor_comissao_agencia) || 0;
      if (caPerc > 0) {
        boxCa.style.display = 'inline-block';
        elCaPerc.textContent = formatarPercentualCA(caPerc);
        elCaVal.textContent = formatarMoeda(caValor);
      } else {
        boxCa.style.display = 'none';
      }
    }
    if (boxFixoMaq && elFixoMaq) {
      const valFixo = calc.valor_fixo_maquina || (recomendado ? recomendado.valor_fixo_maquina : 0) || 0;
      if (valFixo > 0) {
        boxFixoMaq.style.display = 'inline-block';
        elFixoMaq.textContent = formatarMoeda(valFixo);
      } else {
        boxFixoMaq.style.display = 'none';
      }
    }
  } else {
    if (elVencNome) elVencNome.textContent = 'Nenhum fornecedor';
    if (elValTotal) elValTotal.textContent = 'R$ 0,00';
    if (elValRotulo) elValRotulo.textContent = 'R$ 0,000 / un';
    if (elVencMat) elVencMat.textContent = 'R$ 0,00/m²';
    if (elVencTot) elVencTot.textContent = 'R$ 0,00/m²';

    if (elSubtotal) elSubtotal.textContent = 'R$ 0,00';
    if (elUfAliq) elUfAliq.textContent = 'PR 0%';
    if (elIcms) elIcms.textContent = 'R$ 0,00';
    if (elFrete) elFrete.textContent = 'R$ 0,00';
    if (boxCa) boxCa.style.display = 'none';
    if (boxFixoMaq) boxFixoMaq.style.display = 'none';
  }

  // Barreira de Orçamento: Acima do limite máximo configurado exibe aviso, mas botões PERMANECEM HABILITADOS
  const maxM2Permitido = parseFloat(calc.limite_max_m2) || parseFloat(state.configuracoes?.limite_max_m2) || 101.0;
  const barreiraAtiva = !!calc.barreira_metragem || (calc.area_total_m2 > maxM2Permitido);
  const msgBarreira = calc.mensagem_barreira || `Atenção: Essa metragem (${formatarNumero(calc.area_total_m2, 2)} m²) está acima do limite máximo de ${formatarNumero(maxM2Permitido, 1)} m².`;

  if (cardVencedor) {
    if (barreiraAtiva) {
      cardVencedor.classList.add('card-abaixo-minimo');
      if (avisoBarreiraEl) {
        avisoBarreiraEl.style.display = 'flex';
        if (txtAvisoBarreira) {
          txtAvisoBarreira.textContent = msgBarreira;
        }
      }
      if (badgeStatusTitulo) {
        badgeStatusTitulo.textContent = `METRAGEM ACIMA DO MÁXIMO (${formatarNumero(maxM2Permitido, 1)} m²)`;
      }
    } else {
      cardVencedor.classList.remove('card-abaixo-minimo');
      if (avisoBarreiraEl) avisoBarreiraEl.style.display = 'none';
      if (badgeStatusTitulo) {
        badgeStatusTitulo.textContent = 'ORÇAMENTO RECOMENDADO';
      }
    }

    // Botões de geração, salvamento e PDF permanecem 100% habilitados para o vendedor
    [btnSalvar, btnAtualizar, btnBaixarPdf, btnWhats].forEach(btn => {
      if (btn) {
        btn.disabled = false;
        btn.style.opacity = '1';
        btn.style.cursor = 'pointer';
        btn.title = barreiraAtiva ? msgBarreira : '';
      }
    });
  }

  // 2. Métricas da Planilha
  const elAreaUnit = document.getElementById('res-area-unitaria');
  const elDimFolga = document.getElementById('res-dimensoes-folga');
  const elAreaTot = document.getElementById('res-area-total');
  const elTiragemRes = document.getElementById('res-tiragem-resumo');
  const elCustoMaq = document.getElementById('res-custo-maquina');
  const elFaixaMaq = document.getElementById('res-faixa-maquina');
  const elCustoAcab = document.getElementById('res-custo-acabamentos');
  const elPreImp = document.getElementById('res-pre-impressao');
  const elQtdMod = document.getElementById('res-qtd-modelos-texto');

  if (elAreaUnit) elAreaUnit.textContent = `${formatarNumero(calc.area_unitaria_m2, 4)} m²`;
  if (elDimFolga) elDimFolga.textContent = `(${calc.altura_com_folga_mm} × ${calc.largura_com_folga_mm} mm)`;
  if (elAreaTot) elAreaTot.textContent = `${formatarNumero(calc.area_total_m2, 2)} m²`;
  if (elTiragemRes) {
    const maxInfo = parseFloat(calc.limite_max_m2) || parseFloat(state.configuracoes?.limite_max_m2) || 101.0;
    const qtdIt = calc.qtd_itens || (Array.isArray(calc.itens) ? calc.itens.length : 1);
    const prefItens = qtdIt > 1 ? `${qtdIt} itens · ` : '';
    elTiragemRes.textContent = `${prefItens}${formatarNumero(calc.tiragem, 0)} rótulos · Máx: ${formatarNumero(maxInfo, 1)} m²`;
  }
  if (elCustoMaq) elCustoMaq.textContent = `${formatarMoeda(calc.custo_maquina_m2)} / m²`;
  if (elFaixaMaq) {
    const fixoTexto = (calc.valor_fixo_maquina > 0) ? ` · Fixo: ${formatarMoeda(calc.valor_fixo_maquina)}` : '';
    elFaixaMaq.textContent = `Metragem: ${formatarNumero(calc.area_total_m2, 1)} m²${fixoTexto}`;
  }
  if (elCustoAcab) elCustoAcab.textContent = `${formatarMoeda(calc.custo_acabamentos_m2)} / m²`;
  if (elPreImp) elPreImp.textContent = formatarMoeda(calc.pre_impressao_total);
  if (elQtdMod) {
    const custoMod = calc.custo_pre_impressao_modelo !== undefined && calc.custo_pre_impressao_modelo !== null
      ? calc.custo_pre_impressao_modelo 
      : ((state.configuracoes && state.configuracoes.custo_pre_impressao_modelo) || 10);
    elQtdMod.textContent = `${calc.qtd_modelos} arte(s) × ${formatarMoeda(custoMod)}`;
  }

  // 3. Tabela Comparativa de Fornecedores
  const tbody = document.getElementById('lista-comparativo-body');
  if (!tbody) return;

  tbody.innerHTML = '';
  calc.comparativo_fornecedores.forEach(f => {
    const isRecomendado = f.recomendado || f.vencedor;
    const tr = document.createElement('tr');
    if (isRecomendado) tr.className = 'row-vencedor row-recomendado';

    let badge = '';
    if (isRecomendado) {
      badge = '<span class="badge-winner badge-recommended">RECOMENDADO</span>';
    } else if (f.fornece) {
      badge = '<span class="badge-available">Disponível</span>';
    } else {
      badge = '<span class="badge-none">Não Fornece</span>';
    }

    tr.innerHTML = `
      <td><strong>${f.fornecedor_nome}</strong></td>
      <td>${f.fornece ? formatarMoeda(f.preco_material_m2) : '-'}</td>
      <td>${f.fornece ? formatarMoeda(f.custo_total_m2) : '-'}</td>
      <td><strong>${f.fornece ? formatarMoeda(f.valor_total) : '-'}</strong></td>
      <td>${f.fornece ? formatarMoeda(f.valor_por_rotulo, 3) : '-'}</td>
      <td>${badge}</td>
    `;
    tbody.appendChild(tr);
  });
}

// ============================================================================
// Salvar / Atualizar Orçamento
// ============================================================================

async function salvarOrcamento() {
  if (!state.ultimoCalculo) {
    mostrarToast('Preencha as informações antes de salvar', 'error');
    return;
  }

  const clienteNome = document.getElementById('cliente_nome')?.value.trim();
  const clienteContato = document.getElementById('cliente_contato')?.value.trim() || '';
  const descricao = document.getElementById('descricao_produto')?.value.trim();
  const vendedor = document.getElementById('vendedor')?.value;
  const telefone = document.getElementById('cliente_telefone')?.value.trim() || '';
  const telefone2 = document.getElementById('cliente_telefone2')?.value.trim() || '';
  const condicoes = document.getElementById('condicoes_pagamento')?.value.trim();
  const prazo = document.getElementById('prazo_entrega')?.value.trim();
  const observacoes = document.getElementById('observacoes')?.value.trim();

  const matId = parseInt(document.getElementById('material_id')?.value) || 0;
  if (!matId) {
    mostrarToast('Por favor, selecione o material adesivo', 'error');
    document.getElementById('material_id')?.focus();
    return;
  }

  if (!clienteNome) {
    mostrarToast('Por favor, informe o nome do cliente', 'error');
    document.getElementById('cliente_nome')?.focus();
    return;
  }

  if (!clienteContato) {
    mostrarToast('Por favor, informe o Nome do Comprador / Contato.', 'error');
    document.getElementById('cliente_contato')?.focus();
    return;
  }

  if (!descricao) {
    mostrarToast('Por favor, informe a descrição do rótulo', 'error');
    document.getElementById('descricao_produto')?.focus();
    return;
  }

  // Validar itens adicionais caso existam cards adicionados
  const cardsAdicionais = document.querySelectorAll('#container-itens-adicionais .card-item-adicional');
  for (let i = 0; i < cardsAdicionais.length; i++) {
    const card = cardsAdicionais[i];
    const numIt = String(i + 2).padStart(2, '0');
    const descAdic = card.querySelector('.item-adic-descricao')?.value.trim();
    const altAdic = parseFloat(card.querySelector('.item-adic-altura')?.value) || 0;
    const largAdic = parseFloat(card.querySelector('.item-adic-largura')?.value) || 0;
    const tirAdic = parseInt(card.querySelector('.item-adic-tiragem')?.value) || 0;

    if (!descAdic) {
      mostrarToast(`Por favor, informe a descrição do Item ${numIt}`, 'error');
      card.querySelector('.item-adic-descricao')?.focus();
      return;
    }
    if (altAdic <= 0 || largAdic <= 0) {
      mostrarToast(`Por favor, informe a altura e largura do Item ${numIt}`, 'error');
      card.querySelector('.item-adic-altura')?.focus();
      return;
    }
    if (tirAdic <= 0) {
      mostrarToast(`Por favor, informe a tiragem do Item ${numIt}`, 'error');
      card.querySelector('.item-adic-tiragem')?.focus();
      return;
    }
  }

  // Confirmação própria do sistema Vetra antes de salvar/atualizar a OS
  const valorResumo = formatarMoeda(state.ultimoCalculo?.valor_total || 0);
  if (state.ultimoCalculo && !state.ultimoCalculo.limite_valido) {
    const msgAviso = state.ultimoCalculo.mensagem_barreira || state.ultimoCalculo.aviso_limite || 'A metragem calculada está fora dos limites comerciais recomendados.';
    const prosseguir = await vetraConfirm({
      titulo: 'Aviso Comercial · Limite de Metragem',
      mensagem: `${msgAviso}\n\nCliente: ${clienteNome}\nValor Total: ${valorResumo}\n\nDeseja salvar a OS mesmo assim?`,
      textoConfirmar: 'Salvar Mesmo Assim',
      textoCancelar: 'Cancelar',
      variante: 'warning'
    });
    if (!prosseguir) return;
  } else {
    const ehEdicao = Boolean(state.editandoOrcamentoId);
    const prosseguir = await vetraConfirm({
      titulo: ehEdicao ? `Confirmar Atualização (${state.editandoOrcamentoNumero})` : 'Confirmar Salvamento de OS',
      mensagem: ehEdicao
        ? `Deseja salvar as alterações na OS para o cliente ${clienteNome}?\n\nValor Total: ${valorResumo}`
        : `Deseja salvar o orçamento e gerar a OS para o cliente ${clienteNome}?\n\nValor Total: ${valorResumo}`,
      textoConfirmar: ehEdicao ? 'Salvar Alterações' : 'Salvar OS',
      textoCancelar: 'Cancelar',
      variante: 'primary'
    });
    if (!prosseguir) return;
  }

  const estadoDestino = document.getElementById('estado_destino')?.value || (state.ultimoCalculo?.estado_destino || 'PR');
  const valorFrete = parseFloat(document.getElementById('valor_frete')?.value) || (state.ultimoCalculo?.valor_frete || 0);
  const pistas = parseInt(document.getElementById('pistas')?.value) || (state.ultimoCalculo?.pistas || 1);
  const quantidadePorRolo = parseInt(document.getElementById('quantidade_por_rolo')?.value) || (state.ultimoCalculo?.quantidade_por_rolo || 0);
  const comissaoAgencia = parseFloat(document.getElementById('comissao_agencia')?.value) || (state.ultimoCalculo?.comissao_agencia || 0);
  const todosItens = coletarTodosItensDoFormulario(true);

  const payload = {
    ...state.ultimoCalculo,
    cliente_nome: clienteNome,
    cliente_contato: clienteContato,
    descricao_produto: descricao,
    vendedor: vendedor,
    cliente_telefone: telefone,
    cliente_telefone2: telefone2,
    pistas: pistas,
    quantidade_por_rolo: quantidadePorRolo,
    comissao_agencia: comissaoAgencia,
    itens: todosItens,
    estado_destino: estadoDestino,
    valor_frete: valorFrete,
    condicoes_pagamento: condicoes,
    prazo_entrega: prazo,
    observacoes: observacoes
  };

  try {
    let res, data;
    if (state.editandoOrcamentoId) {
      // Atualizando orçamento existente
      let url = `/api/orcamentos/${state.editandoOrcamentoId}`;
      if (state.adminAutenticado) {
        url += `?admin=1`;
        if (state.adminToken) url += `&admin_token=${encodeURIComponent(state.adminToken)}`;
      } else {
        url += `?vendedor=${encodeURIComponent(state.vendedorAtivo || 'Comercial Interno')}`;
      }
      res = await fetch(url, {
        method: 'PUT',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
      data = await res.json();
      if (res.status === 403) {
        mostrarToast(data.erro || 'Acesso negado: este orçamento pertence a outro vendedor', 'error');
        return;
      }
      if (data.sucesso) {
        state.orcamentoModificado = false;
        state.orcamentoSalvo = true;
        mostrarToast(`Orçamento ${state.editandoOrcamentoNumero} atualizado com sucesso!`);
        cancelarEdicao();
      } else {
        mostrarToast(data.erro || 'Erro ao atualizar', 'error');
      }
    } else {
      // Criando novo orçamento
      res = await fetch('/api/orcamentos', {
        method: 'POST',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
      data = await res.json();
      if (data.sucesso) {
        state.orcamentoModificado = false;
        state.orcamentoSalvo = true;
        const codigoOs = data.numero_os ? ` (${data.numero_os})` : '';
        mostrarToast(`Orçamento ${data.numero_orcamento}${codigoOs} salvo com sucesso!`);
      } else {
        mostrarToast(data.erro || 'Erro ao salvar', 'error');
      }
    }

    await carregarOrcamentos();
  } catch (e) {
    console.error('Erro ao salvar:', e);
    mostrarToast('Erro de conexão ao salvar', 'error');
  }
}

window.cancelarEdicao = function() {
  state.editandoOrcamentoId = null;
  state.editandoOrcamentoNumero = null;
  const banner = document.getElementById('banner-edicao');
  if (banner) banner.style.display = 'none';

  const btnSalvar = document.getElementById('btn-salvar-orcamento');
  if (btnSalvar) btnSalvar.style.display = 'block';

  const btnAtualizar = document.getElementById('btn-atualizar-orcamento');
  if (btnAtualizar) btnAtualizar.style.display = 'none';
};

window.salvarAlteracoesOrcamentoAtual = salvarOrcamento;

async function limparFormulario() {
  if (temOrcamentoNaoSalvo()) {
    const confirmado = await vetraConfirm({
      titulo: 'Limpar Formulário',
      mensagem: 'Você possui dados preenchidos que ainda não foram salvos.\n\nDeseja realmente limpar o formulário para iniciar uma nova cotação?',
      textoConfirmar: 'Limpar Tudo',
      textoCancelar: 'Cancelar',
      variante: 'warning'
    });
    if (!confirmado) return;
  }

  limparFormularioCompletoSilencioso();

  const selVend = document.getElementById('vendedor');
  if (selVend && state.vendedorAtivo) {
    selVend.value = state.vendedorAtivo;
  }

  mostrarToast('Formulário limpo para nova cotação');
}

// ============================================================================
// Histórico de Orçamentos Salvos
// ============================================================================

function configurarFiltrosHistorico() {
  const filtroBusca = document.getElementById('filtro-busca');
  if (filtroBusca) {
    filtroBusca.addEventListener('input', () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(carregarOrcamentos, 250);
    });
  }

  const filtroStatus = document.getElementById('filtro-status');
  if (filtroStatus) {
    filtroStatus.addEventListener('change', carregarOrcamentos);
  }

  const filtroAdminVend = document.getElementById('filtro-vendedor-admin');
  if (filtroAdminVend) {
    filtroAdminVend.addEventListener('change', carregarOrcamentos);
  }
}

function renderizarTabelaOrcamentos() {
  const tbody = document.getElementById('lista-orcamentos-body');
  if (!tbody) return;

  if (state.orcamentos.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="15" class="text-center py-4 text-muted">
          Nenhum orçamento encontrado. Faça uma simulação na aba "Simulador Vendedor" e clique em "Salvar Orçamento".
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = '';
  state.orcamentos.forEach(orc => {
    const tr = document.createElement('tr');
    const dt = orc.data_criacao ? new Date(orc.data_criacao).toLocaleDateString('pt-BR') : '-';
    const numOs = orc.numero_os || (orc.id ? `OS-${String(orc.id).padStart(4, '0')}` : '-');

    let statusClass = 'badge-available';
    if (orc.status === 'Aprovado') statusClass = 'badge-winner';
    if (orc.status === 'Reprovado') statusClass = 'badge-none';

    tr.innerHTML = `
      <td><span class="badge-os">${numOs}</span></td>
      <td><strong>${orc.numero_orcamento}</strong></td>
      <td>${dt}</td>
      <td><strong>${orc.cliente_nome}</strong></td>
      <td>${orc.descricao_produto}</td>
      <td>${orc.material_nome}</td>
      <td>${formatarNumero(orc.tiragem, 0)}</td>
      <td><span class="badge-subtle">${orc.estado_destino || 'PR'} (${parseFloat(orc.aliquota_icms || 0)}%)</span></td>
      <td>${parseFloat(orc.valor_frete || 0) > 0 ? formatarMoeda(orc.valor_frete) : '<span class="text-muted">R$ 0,00</span>'}</td>
      <td><span class="badge-winner badge-recommended" title="Fornecedor Recomendado">${orc.fornecedor_recomendado || orc.fornecedor_vencedor || '-'}</span></td>
      <td><strong>${formatarMoeda(orc.valor_total)}</strong></td>
      <td>${formatarMoeda(orc.valor_por_rotulo, 3)}</td>
      <td>${orc.vendedor}</td>
      <td><span class="${statusClass}">${orc.status}</span></td>
      <td class="text-center actions-cell">
        <div class="acoes-cell-wrapper">
          <button type="button" class="btn-table-view" title="Visualizar Proposta Comercial" onclick="window.abrirModalProposta(${orc.id})">
            ${UI_ICONS.eye} Ver
          </button>
          <button type="button" class="btn-table-menu-trigger" id="btn-trigger-acoes-${orc.id}" title="Mais Opções" onclick="window.toggleMenuAcoes(${orc.id}, event)">
            Ações ▾
          </button>
        </div>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

window.toggleMenuAcoes = function(id, event) {
  if (event) {
    event.stopPropagation();
    event.preventDefault();
  }
  let popover = document.getElementById('menu-acoes-popover');
  if (!popover) {
    popover = document.createElement('div');
    popover.id = 'menu-acoes-popover';
    popover.className = 'menu-acoes-popover';
    document.body.appendChild(popover);
  }

  // Se já estiver aberto para este mesmo orçamento, fecha
  if (popover.style.display === 'block' && popover.dataset.orcamentoId === String(id)) {
    window.fecharMenuAcoes();
    return;
  }

  const orc = state.orcamentos.find(o => o.id === id);
  if (!orc) return;

  popover.dataset.orcamentoId = String(id);
  popover.innerHTML = `
    <div class="menu-item" onclick="window.fecharMenuAcoes(); window.abrirModalProposta(${id})">
      <span class="menu-icon">${UI_ICONS.eye}</span>
      <span>Visualizar Proposta</span>
    </div>
    <div class="menu-item" onclick="window.fecharMenuAcoes(); window.baixarPdfOrcamento(${id})">
      <span class="menu-icon">${UI_ICONS.download}</span>
      <span>Baixar em PDF</span>
    </div>
    <div class="menu-item" onclick="window.fecharMenuAcoes(); window.copiarWhatsAppOrcamento(${id})">
      <span class="menu-icon">${UI_ICONS.message}</span>
      <span>Copiar para WhatsApp</span>
    </div>
    <div class="menu-item" onclick="window.fecharMenuAcoes(); window.carregarOrcamentoNoFormulario(${id})">
      <span class="menu-icon">${UI_ICONS.edit}</span>
      <span>Editar / Recalcular</span>
    </div>
    <div class="menu-item" onclick="window.fecharMenuAcoes(); window.abrirModalStatus(${id})">
      <span class="menu-icon">${UI_ICONS.refresh}</span>
      <span>Atualizar Status</span>
    </div>
    <div class="menu-item" onclick="window.fecharMenuAcoes(); window.duplicarOrcamento(${id})">
      <span class="menu-icon">${UI_ICONS.copy}</span>
      <span>Duplicar Orçamento</span>
    </div>
    <div class="menu-divider"></div>
    <div class="menu-item text-danger" onclick="window.fecharMenuAcoes(); window.excluirOrcamento(${id})">
      <span class="menu-icon">${UI_ICONS.trash}</span>
      <span>Excluir Orçamento</span>
    </div>
  `;

  document.querySelectorAll('.btn-table-menu-trigger').forEach(b => b.classList.remove('active'));
  const trigger = event ? event.currentTarget : document.getElementById(`btn-trigger-acoes-${id}`);
  if (trigger) trigger.classList.add('active');

  popover.style.display = 'block';

  // Posicionamento inteligente (evita cortes e ajusta se estiver próximo ao rodapé)
  const rect = trigger ? trigger.getBoundingClientRect() : { right: 200, bottom: 100, top: 100 };
  const popoverWidth = 215;
  let left = rect.right - popoverWidth;
  if (left < 10) left = 10;

  const popoverHeight = popover.offsetHeight || 260;
  let top = rect.bottom + 4;
  if (top + popoverHeight > window.innerHeight && rect.top > popoverHeight) {
    top = rect.top - popoverHeight - 4;
  }

  popover.style.top = `${top}px`;
  popover.style.left = `${left}px`;
};

window.fecharMenuAcoes = function() {
  const popover = document.getElementById('menu-acoes-popover');
  if (popover) {
    popover.style.display = 'none';
    delete popover.dataset.orcamentoId;
  }
  document.querySelectorAll('.btn-table-menu-trigger').forEach(b => b.classList.remove('active'));
};

window.carregarOrcamentoNoFormulario = function(id) {
  const orc = state.orcamentos.find(o => o.id === id);
  if (!orc) return;

  state.editandoOrcamentoId = orc.id;
  state.editandoOrcamentoNumero = orc.numero_orcamento;

  const containerAdicionais = document.getElementById('container-itens-adicionais');
  if (containerAdicionais) containerAdicionais.innerHTML = '';

  const listaItens = (Array.isArray(orc.itens) && orc.itens.length > 0) ? orc.itens : null;
  const itemPrimario = listaItens ? listaItens[0] : orc;

  document.getElementById('cliente_nome').value = orc.cliente_nome || '';
  if (document.getElementById('cliente_contato')) document.getElementById('cliente_contato').value = orc.cliente_contato || '';
  document.getElementById('descricao_produto').value = itemPrimario.descricao_produto || orc.descricao_produto || '';
  document.getElementById('vendedor').value = orc.vendedor || 'Vendedor Geral';
  document.getElementById('cliente_telefone').value = formatarTelefoneInput(orc.cliente_telefone || '');
  if (document.getElementById('cliente_telefone2')) {
    document.getElementById('cliente_telefone2').value = formatarTelefoneInput(orc.cliente_telefone2 || '');
  }
  document.getElementById('altura_mm').value = itemPrimario.altura_mm != null ? itemPrimario.altura_mm : (orc.altura_mm != null ? orc.altura_mm : 0);
  document.getElementById('largura_mm').value = itemPrimario.largura_mm != null ? itemPrimario.largura_mm : (orc.largura_mm != null ? orc.largura_mm : 0);
  document.getElementById('qtd_modelos').value = itemPrimario.qtd_modelos != null ? itemPrimario.qtd_modelos : (orc.qtd_modelos != null ? orc.qtd_modelos : 0);
  document.getElementById('tiragem').value = itemPrimario.tiragem != null ? itemPrimario.tiragem : (orc.tiragem != null ? orc.tiragem : 0);
  if (document.getElementById('pistas')) {
    const pPrim = itemPrimario.pistas != null ? itemPrimario.pistas : orc.pistas;
    document.getElementById('pistas').value = pPrim != null && pPrim >= 1 ? pPrim : 1;
  }
  if (document.getElementById('quantidade_por_rolo')) {
    const rPrim = itemPrimario.quantidade_por_rolo != null ? itemPrimario.quantidade_por_rolo : orc.quantidade_por_rolo;
    document.getElementById('quantidade_por_rolo').value = (rPrim && rPrim > 0) ? rPrim : '';
  }
  document.getElementById('material_id').value = orc.material_id;
  document.getElementById('chk_laminacao').checked = Boolean(itemPrimario.laminacao);
  document.getElementById('chk_verniz').checked = Boolean(itemPrimario.verniz);
  document.getElementById('chk_hot_stamping').checked = Boolean(itemPrimario.hot_stamping);
  document.getElementById('chk_serigrafia').checked = Boolean(itemPrimario.serigrafia);

  if (listaItens && listaItens.length > 1) {
    listaItens.slice(1).forEach(it => {
      window.adicionarItemAdicional(it);
    });
  }

  if (document.getElementById('estado_destino')) {
    document.getElementById('estado_destino').value = orc.estado_destino || 'PR';
  }
  if (document.getElementById('valor_frete')) {
    document.getElementById('valor_frete').value = (parseFloat(orc.valor_frete) || 0).toFixed(2);
  }
  if (document.getElementById('comissao_agencia')) {
    document.getElementById('comissao_agencia').value = (orc.comissao_agencia && parseFloat(orc.comissao_agencia) > 0) ? orc.comissao_agencia : '';
  }

  document.getElementById('condicoes_pagamento').value = orc.condicoes_pagamento || '28 dias';
  document.getElementById('prazo_entrega').value = orc.prazo_entrega || '5 a 7 dias úteis';
  document.getElementById('observacoes').value = orc.observacoes || '';

  // Banner
  const banner = document.getElementById('banner-edicao');
  if (banner) {
    const osIdent = orc.numero_os ? `[${orc.numero_os}] ` : '';
    document.getElementById('banner-orc-numero').textContent = `${osIdent}${orc.numero_orcamento}`;
    banner.style.display = 'flex';
  }

  const btnSalvar = document.getElementById('btn-salvar-orcamento');
  if (btnSalvar) btnSalvar.style.display = 'none';

  const btnAtualizar = document.getElementById('btn-atualizar-orcamento');
  if (btnAtualizar) {
    document.getElementById('btn-atualizar-numero').textContent = orc.numero_orcamento;
    btnAtualizar.style.display = 'block';
  }

  // Mudar para aba do simulador
  document.getElementById('btn-tab-orcamento').click();
  atualizarEstadoBotaoAdicionarItem();
  executarCalculoLive();
  mostrarToast(`Orçamento ${orc.numero_orcamento} carregado para edição`);
};

window.duplicarOrcamento = async function(id) {
  try {
    let url = `/api/orcamentos/${id}/duplicar`;
    if (state.adminAutenticado) {
      url += `?admin=1`;
      if (state.adminToken) url += `&admin_token=${encodeURIComponent(state.adminToken)}`;
    } else {
      url += `?vendedor=${encodeURIComponent(state.vendedorAtivo || 'Comercial Interno')}`;
    }
    const res = await fetch(url, {
      method: 'POST',
      headers: getAuthHeaders()
    });
    const data = await res.json();
    if (res.status === 403) {
      mostrarToast(data.erro || 'Acesso negado: este orçamento pertence a outro vendedor', 'error');
      return;
    }
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      carregarOrcamentos();
    } else {
      mostrarToast(data.erro || 'Erro ao duplicar', 'error');
    }
  } catch (e) {
    console.error('Erro ao duplicar:', e);
  }
};

window.excluirOrcamento = async function(id) {
  const orc = state.orcamentos.find(o => o.id === id);
  const num = orc ? orc.numero_orcamento : 'selecionado';
  const confirmado = await vetraConfirm({
    titulo: 'Excluir Orçamento',
    mensagem: `Deseja realmente excluir o orçamento ${num}?\n\nEsta ação não pode ser desfeita.`,
    textoConfirmar: 'Excluir',
    textoCancelar: 'Cancelar',
    variante: 'danger'
  });
  if (!confirmado) return;

  try {
    let url = `/api/orcamentos/${id}`;
    if (state.adminAutenticado) {
      url += `?admin=1`;
      if (state.adminToken) url += `&admin_token=${encodeURIComponent(state.adminToken)}`;
    } else {
      url += `?vendedor=${encodeURIComponent(state.vendedorAtivo || 'Comercial Interno')}`;
    }
    const res = await fetch(url, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    const data = await res.json();
    if (res.status === 403) {
      mostrarToast(data.erro || 'Acesso negado: você só pode excluir seus próprios orçamentos', 'error');
      return;
    }
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      carregarOrcamentos();
    } else {
      mostrarToast(data.erro || 'Erro ao excluir', 'error');
    }
  } catch (e) {
    console.error('Erro ao excluir:', e);
  }
};

// ============================================================================
// Modal de Atualização de Status
// ============================================================================

window.abrirModalStatus = function(id) {
  const orc = state.orcamentos.find(o => o.id === id);
  if (!orc) return;

  document.getElementById('edit-orc-id').value = orc.id;
  document.getElementById('edit-orc-status').value = orc.status || 'Pendente';
  document.getElementById('edit-orc-obs').value = orc.observacoes || '';
  abrirModal('modal-status');
};

window.salvarAtualizacaoStatus = async function() {
  const id = document.getElementById('edit-orc-id').value;
  const status = document.getElementById('edit-orc-status').value;
  const obs = document.getElementById('edit-orc-obs').value;

  try {
    let url = `/api/orcamentos/${id}`;
    if (state.adminAutenticado) {
      url += `?admin=1`;
      if (state.adminToken) url += `&admin_token=${encodeURIComponent(state.adminToken)}`;
    } else {
      url += `?vendedor=${encodeURIComponent(state.vendedorAtivo || 'Comercial Interno')}`;
    }
    const res = await fetch(url, {
      method: 'PUT',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ status: status, observacoes: obs })
    });
    const data = await res.json();
    if (res.status === 403) {
      mostrarToast(data.erro || 'Acesso negado: este orçamento pertence a outro vendedor', 'error');
      return;
    }
    if (data.sucesso) {
      mostrarToast('Status atualizado com sucesso!');
      fecharModal('modal-status');
      carregarOrcamentos();
    } else {
      mostrarToast(data.erro || 'Erro ao atualizar', 'error');
    }
  } catch (e) {
    console.error('Erro:', e);
  }
};

// ============================================================================
// Modal de Proposta Comercial & Impressão
// ============================================================================

function formatarNumeroDecimal(valor, casas = 2) {
  const num = parseFloat(valor) || 0;
  return num.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas });
}

function formatarDataBrasileira(dtStr) {
  if (!dtStr) {
    const d = new Date();
    return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}/${d.getFullYear()}`;
  }
  const d = new Date(dtStr);
  if (isNaN(d.getTime())) return dtStr;
  return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}/${d.getFullYear()}`;
}

function renderizarConteudoModalProposta(orc) {
  state.orcamentoVisualizado = orc;
  const container = document.getElementById('modal-proposta-conteudo');
  if (!container) return;

  const dataDoc = formatarDataBrasileira(orc.data_criacao);
  const numeroExibicao = orc.numero_orcamento || '052765';
  const numSubItem = numeroExibicao.includes('.') ? numeroExibicao : `${numeroExibicao}.01`;

  const listaItens = (Array.isArray(orc.itens) && orc.itens.length > 0) ? orc.itens : [{
    descricao_produto: orc.descricao_produto || 'Rótulo Personalizado',
    altura_mm: orc.altura_mm || 0,
    largura_mm: orc.largura_mm || 0,
    qtd_modelos: orc.qtd_modelos || orc.quantidade_modelos || 1,
    tiragem: orc.tiragem || 0,
    pistas: orc.pistas || 1,
    quantidade_por_rolo: orc.quantidade_por_rolo || 0,
    laminacao: Boolean(orc.laminacao),
    verniz: Boolean(orc.verniz),
    hot_stamping: Boolean(orc.hot_stamping),
    serigrafia: Boolean(orc.serigrafia)
  }];

  const caStrProposta = formatarPercentualCA(orc.comissao_agencia);
  const caBlocoProposta = caStrProposta ? ` &middot; <strong>Comissão de Agência (CA):</strong> ${caStrProposta}` : '';

  const blocosItensHtml = listaItens.map((it, idx) => {
    const numStr = String(idx + 1).padStart(2, '0');
    let acabItem = [];
    if (it.laminacao) acabItem.push('Laminação');
    if (it.verniz) acabItem.push('Verniz');
    if (it.hot_stamping) acabItem.push('Hot Stamping');
    if (it.serigrafia) acabItem.push('Serigrafia');
    const acabTextoOficial = acabItem.length > 0 ? `. Acabamento: ${acabItem.join(', ')}.` : '';
    const qtdRoloItem = parseInt(it.quantidade_por_rolo) || 0;
    const roloTextoOficial = qtdRoloItem > 0 ? ` &middot; <strong>Quantidade por Rolo:</strong> ${formatarNumero(qtdRoloItem, 0)}` : '';
    const caSufixo = (idx === listaItens.length - 1) ? caBlocoProposta : '';

    return `
      <div class="proposta-item-linha1" style="${idx > 0 ? 'margin-top: 8px;' : ''}">
        <span class="proposta-item-num">${numStr}</span>
        <span class="proposta-item-qtd-desc">${formatarNumero(it.tiragem, 0)} Rótulos - ${it.descricao_produto || orc.descricao_produto}</span>
      </div>
      <div class="proposta-item-linha2">
        ${it.largura_mm}x${it.altura_mm}mm em ${orc.material_nome}${acabTextoOficial} &middot; <strong>Quantidade de Modelos:</strong> ${it.qtd_modelos || it.quantidade_modelos || 1} &middot; <strong>Quantidade de Pistas:</strong> ${it.pistas || 1}${roloTextoOficial}${caSufixo}
      </div>
    `;
  }).join('');

  // Fornecedor Recomendado (somente para visão interna do vendedor)
  const fornecedorNome = orc.fornecedor_recomendado || orc.fornecedor_vencedor || '-';
  const metragemTotal = orc.area_total_m2 ? parseFloat(orc.area_total_m2).toFixed(2) : (orc.metragem_total_m2 ? parseFloat(orc.metragem_total_m2).toFixed(2) : '-');

  const ufDest = (orc.estado_destino || 'PR').toUpperCase();
  const aliqIcms = parseFloat(orc.aliquota_icms) || 0;
  const valFrete = parseFloat(orc.valor_frete) || 0;
  const valIcms = parseFloat(orc.valor_icms) || 0;
  let subtotal = parseFloat(orc.subtotal_produtos) || 0;
  const valTotal = parseFloat(orc.valor_total) || 0;
  if (subtotal <= 0 && valTotal > 0) {
    subtotal = Math.max(0, valTotal - valFrete - valIcms);
  }

  // Comparativo de fornecedores para o painel interno
  let tabelaCompHtml = '';
  if (orc.comparativo_fornecedores && orc.comparativo_fornecedores.length > 0) {
    tabelaCompHtml = `
      <div class="mt-3">
        <h5 style="font-size: 0.85rem; font-weight: 700; color: var(--text-dark); margin-bottom: 0.5rem;">Comparativo de Todos os Fornecedores (Visão Interna):</h5>
        <table class="comparativo-table" style="font-size: 0.8rem; width: 100%;">
          <thead>
            <tr>
              <th>Fornecedor</th>
              <th>Material / m²</th>
              <th>Total / m²</th>
              <th>Valor Total</th>
              <th>R$ / Rótulo</th>
            </tr>
          </thead>
          <tbody>
            ${orc.comparativo_fornecedores.map(f => {
              const isRec = f.recomendado || f.vencedor;
              return `
              <tr class="${isRec ? 'row-recomendado' : ''}">
                <td>${f.fornecedor_nome} ${isRec ? '(Recomendado)' : ''}</td>
                <td>${f.fornece ? formatarMoeda(f.preco_material_m2) : 'Não Fornece'}</td>
                <td>${f.fornece ? formatarMoeda(f.custo_total_m2) : '-'}</td>
                <td><strong>${f.fornece ? formatarMoeda(f.valor_total) : '-'}</strong></td>
                <td>${f.fornece ? formatarMoeda(f.valor_por_rotulo, 3) : '-'}</td>
              </tr>
            `;}).join('')}
          </tbody>
        </table>
      </div>
    `;
  }

  container.innerHTML = `
    <div class="proposta-container-modal">
      
      <!-- ======================================================== -->
      <!-- FOLHA OFICIAL VETRA (MODELO DE PROPOSTA COMERCIAL / PDF) -->
      <!-- O fornecedor NÃO aparece nesta folha (apenas o material)  -->
      <!-- ======================================================== -->
      <div class="proposta-folha-oficial" id="documento-impresso-proposta">
        
        <!-- Cabeçalho: Data + Cliente à esquerda, Logo Vetra à direita -->
        <div class="proposta-topo-grid">
          <div class="proposta-topo-esquerda">
            <div class="proposta-caixa-data">
              <span class="proposta-cidade">Curitiba</span>
              <span class="proposta-data-valor">${dataDoc}</span>
            </div>
            
            <div class="proposta-destinatario">
              <div class="proposta-dest-a">À</div>
              <div class="proposta-dest-empresa">${orc.cliente_nome || 'Cliente'}</div>
              <div class="proposta-dest-contato">At. ${orc.cliente_contato || 'Depto. de Compras'}</div>
              <div class="proposta-dest-fone">Fone: ${orc.cliente_telefone ? formatarTelefoneInput(orc.cliente_telefone) : '-'}</div>
            </div>
          </div>

          <div class="proposta-topo-direita">
            <img src="/static/img/logo_completa.jpg" alt="Vetra - Proposta Comercial" class="proposta-logo-oficial">
          </div>
        </div>

        <!-- Parágrafo de Introdução -->
        <p class="proposta-paragrafo-abertura">
          Prezado cliente, Apresentamos nossa proposta orçamentária para a confecção do(s) servico(s) conforme especificações abaixo :
        </p>

        <!-- Barra Azul de Título dos Itens -->
        <div class="proposta-barra-solicitacao">
          Ítem(s) solicitado(s) da OS nro : ${orc.numero_os || (orc.id ? `OS-${String(orc.id).padStart(4, '0')}` : numeroExibicao)} (Orçamento: ${numeroExibicao}).
        </div>

        <!-- Itens Formatados Fielmente ao Modelo -->
        <div class="proposta-bloco-item">
          ${blocosItensHtml}
          <div class="proposta-item-totais-linha">
            <span class="proposta-tot-item">Total: R$ ${formatarNumeroDecimal(valTotal, 2)}</span>
            <span class="proposta-tot-item">Pgto: ${orc.condicoes_pagamento || '28 dias'}</span>
            <span class="proposta-tot-item">OS N°: ${orc.numero_os || (orc.id ? `OS-${String(orc.id).padStart(4, '0')}` : 'OS-0000')}</span>
            <span class="proposta-tot-item">Orçamento N°: ${numSubItem}</span>
          </div>
        </div>

        <!-- Nota de Entrega -->
        <div class="proposta-nota-entrega">
          A data da <strong>ENTREGA</strong> será estabelecida após a aprovação da arte final
        </div>

        <!-- Grade de Condições e Aviso Legal -->
        <div class="proposta-condicoes-grid">
          <div class="proposta-cond-esquerda">
            <div class="proposta-validade-rotulo">Validade da proposta : 15 dias</div>
          </div>
          <div class="proposta-cond-direita">
            <div class="proposta-disclaimer-box">
              <p class="proposta-disclaimer-destaque">
                POR TRATAR-SE DE PRODUTOS FEITOS SOB ENCOMENDA (RÓTULOS E ETIQUETAS), A QUANTIDADE CONTRATADA PODERÁ VARIAR EM ATÉ 10% A MAIOR OU A MENOR, SENDO O RESULTANTE FATURADO PARA O CLIENTE COMPRADOR.
              </p>
              <p class="proposta-disclaimer-frete">Frete CIF Curitiba/RMC para pedidos acima de R$ 500,00. Demais regiões FOB.</p>
              <p class="proposta-disclaimer-frete"><strong>UF de Entrega:</strong> ${ufDest}</p>
            </div>
          </div>
        </div>

        <!-- Linhas de Assinatura -->
        <div class="proposta-assinaturas-grid">
          <div class="proposta-ass-col">
            <div class="proposta-ass-texto" style="margin-bottom: 10px;">Atenciosamente,</div>
            <div class="proposta-ass-nome"><strong>Representante:</strong> &nbsp; ${orc.vendedor || 'Representante'}</div>
          </div>
        </div>

        <!-- Rodapé Institucional Oficial Vetra -->
        <footer class="proposta-rodape-oficial">
          <div class="proposta-rodape-empresa">Vetra &mdash; Soluções em Precificação Industrial</div>
          <div class="proposta-rodape-end">Sistema Comercial de Orçamentos de Rótulos e Etiquetas</div>
          <div class="proposta-rodape-site">contato@vetra.app &middot; www.vetra.app</div>
        </footer>
      </div>

      <!-- ======================================================== -->
      <!-- PAINEL INTERNO DO VENDEDOR (NÃO IMPRIME NO ORÇAMENTO)    -->
      <!-- ======================================================== -->
      <div class="proposta-painel-interno-vendedor no-print">
        <details class="proposta-interno-accordion">
          <summary class="proposta-interno-summary">
            <span class="icon">${UI_ICONS.lock}</span>
            <span><strong>Dados Internos de Produção</strong> &middot; Apenas para consulta do vendedor (Não sai no impresso do cliente)</span>
          </summary>
          <div class="proposta-interno-corpo">
            <div class="grid-metricas-mini" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 0.75rem; margin-bottom: 1rem;">
              <div class="metrica-mini-card" style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 0.6rem 0.8rem;">
                <span class="lbl" style="font-size: 0.72rem; color: #64748b; text-transform: uppercase; font-weight: 600; display: block;">Fornecedor Selecionado</span>
                <span class="val highlight" style="font-size: 0.95rem; font-weight: 700; color: #1e3a8a;">${fornecedorNome}</span>
              </div>
              <div class="metrica-mini-card" style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 0.6rem 0.8rem;">
                <span class="lbl" style="font-size: 0.72rem; color: #64748b; text-transform: uppercase; font-weight: 600; display: block;">Metragem Total</span>
                <span class="val" style="font-size: 0.95rem; font-weight: 700; color: #1e293b;">${metragemTotal} m²</span>
              </div>
              <div class="metrica-mini-card" style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 0.6rem 0.8rem;">
                <span class="lbl" style="font-size: 0.72rem; color: #64748b; text-transform: uppercase; font-weight: 600; display: block;">Custo Máquina / m²</span>
                <span class="val" style="font-size: 0.95rem; font-weight: 700; color: #1e293b;">${orc.custo_maquina_m2 ? formatarMoeda(orc.custo_maquina_m2) : '-'}</span>
              </div>
              <div class="metrica-mini-card" style="background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 0.6rem 0.8rem;">
                <span class="lbl" style="font-size: 0.72rem; color: #64748b; text-transform: uppercase; font-weight: 600; display: block;">Custo Acabamentos / m²</span>
                <span class="val" style="font-size: 0.95rem; font-weight: 700; color: #1e293b;">${orc.custo_acabamentos_m2 ? formatarMoeda(orc.custo_acabamentos_m2) : 'R$ 0,00'}</span>
              </div>
            </div>
            ${tabelaCompHtml}
          </div>
        </details>
      </div>

    </div>
  `;
}

window.abrirModalProposta = function(id) {
  const orc = state.orcamentos.find(o => o.id === id);
  if (!orc) return;
  renderizarConteudoModalProposta(orc);
  abrirModal('modal-proposta');
};

function abrirPropostaDoCalculoAtual() {
  if (!state.ultimoCalculo) {
    mostrarToast('Preencha os dados do orçamento primeiro', 'error');
    return;
  }
  const calc = state.ultimoCalculo;
  const clienteNome = document.getElementById('cliente_nome')?.value.trim() || 'Cliente';
  const clienteContato = document.getElementById('cliente_contato')?.value.trim() || '';
  const descricao = document.getElementById('descricao_produto')?.value.trim() || 'Rótulo Personalizado';
  const vendedor = document.getElementById('vendedor')?.value || (state.vendedorAtivo || 'Vendedor');

  const estadoDestino = document.getElementById('estado_destino')?.value || (calc.estado_destino || 'PR');
  const valorFrete = parseFloat(document.getElementById('valor_frete')?.value) || (calc.valor_frete || 0);
  const pistas = parseInt(document.getElementById('pistas')?.value) || (calc.pistas || 1);
  const quantidadePorRolo = parseInt(document.getElementById('quantidade_por_rolo')?.value) || (calc.quantidade_por_rolo || 0);
  const comissaoAgencia = parseFloat(document.getElementById('comissao_agencia')?.value) || (calc.comissao_agencia || 0);

  const orcTemp = {
    ...calc,
    id: 0,
    numero_orcamento: state.editandoOrcamentoNumero || 'SIMULAÇÃO ATUAL',
    cliente_nome: clienteNome,
    cliente_contato: clienteContato,
    descricao_produto: descricao,
    vendedor: vendedor,
    pistas: pistas,
    quantidade_por_rolo: quantidadePorRolo,
    comissao_agencia: comissaoAgencia,
    itens: calc.itens || coletarTodosItensDoFormulario(true),
    estado_destino: estadoDestino,
    aliquota_icms: calc.aliquota_icms || 0,
    valor_frete: valorFrete,
    subtotal_produtos: calc.subtotal_produtos || 0,
    valor_icms: calc.valor_icms || 0,
    data_criacao: new Date().toISOString(),
    condicoes_pagamento: document.getElementById('condicoes_pagamento')?.value || '28 dias',
    prazo_entrega: document.getElementById('prazo_entrega')?.value || '5 a 7 dias úteis',
    observacoes: document.getElementById('observacoes')?.value || '',
    fornecedor_vencedor: (calc.recomendado || calc.vencedor) ? (calc.recomendado || calc.vencedor).fornecedor_nome : '-',
    fornecedor_recomendado: (calc.recomendado || calc.vencedor) ? (calc.recomendado || calc.vencedor).fornecedor_nome : '-'
  };

  renderizarConteudoModalProposta(orcTemp);
  abrirModal('modal-proposta');
}

window.carregarPropostaDoModalNoFormulario = function() {
  fecharModal('modal-proposta');
  if (state.orcamentoVisualizado && state.orcamentoVisualizado.id) {
    window.carregarOrcamentoNoFormulario(state.orcamentoVisualizado.id);
  }
};

// ============================================================================
// ÁREA DE TRANSFERÊNCIA (CLIPBOARD COM FALLBACK UNIVERSAL) & WHATSAPP
// ============================================================================

function copiarTextoParaAreaTransferencia(texto, mensagemSucesso = 'Proposta oficial copiada para a área de transferência! Pronta para o WhatsApp.') {
  if (navigator.clipboard && window.isSecureContext) {
    return navigator.clipboard.writeText(texto)
      .then(() => {
        mostrarToast(mensagemSucesso);
        return true;
      })
      .catch(err => {
        console.warn('Clipboard API falhou, usando fallback textarea:', err);
        return copiarTextoViaTextarea(texto, mensagemSucesso);
      });
  } else {
    return Promise.resolve(copiarTextoViaTextarea(texto, mensagemSucesso));
  }
}

function copiarTextoViaTextarea(texto, mensagemSucesso) {
  let copiado = false;
  try {
    const textarea = document.createElement('textarea');
    textarea.value = texto;
    textarea.setAttribute('readonly', '');
    textarea.style.position = 'fixed';
    textarea.style.top = '-9999px';
    textarea.style.left = '-9999px';
    textarea.style.opacity = '0';
    document.body.appendChild(textarea);
    textarea.focus();
    textarea.select();
    textarea.setSelectionRange(0, textarea.value.length);
    copiado = document.execCommand('copy');
    document.body.removeChild(textarea);
  } catch (e) {
    console.error('Falha no document.execCommand copy:', e);
    copiado = false;
  }

  if (copiado) {
    mostrarToast(mensagemSucesso);
    return true;
  } else {
    vetraCopyDialog({
      titulo: 'Copiar Proposta para WhatsApp',
      mensagem: 'Não foi possível copiar automaticamente. Utilize o botão abaixo ou pressione Ctrl+C:',
      textoCopiar: texto
    });
    return false;
  }
}

window.copiarPropostaDoModal = function() {
  if (!state.orcamentoVisualizado) return;
  copiarTextoProposta(state.orcamentoVisualizado);
};

window.copiarWhatsAppOrcamento = function(id) {
  const orc = state.orcamentos.find(o => o.id === id);
  if (orc) {
    copiarTextoProposta(orc);
  } else {
    mostrarToast('Orçamento não encontrado', 'error');
  }
};

window.copiarWhatsApp = function() {
  if (!state.ultimoCalculo) {
    mostrarToast('Preencha as informações do orçamento no simulador', 'error');
    return;
  }
  const calc = state.ultimoCalculo;
  const cliente = document.getElementById('cliente_nome')?.value.trim() || 'Cliente';
  const clienteContato = document.getElementById('cliente_contato')?.value.trim() || '';

  if (!clienteContato) {
    mostrarToast('Por favor, informe o Nome do Comprador / Contato.', 'error');
    document.getElementById('cliente_contato')?.focus();
    return;
  }

  const descricao = document.getElementById('descricao_produto')?.value.trim() || 'Rótulo Personalizado';
  const cond = document.getElementById('condicoes_pagamento')?.value.trim() || '28 dias';
  const prazo = document.getElementById('prazo_entrega')?.value.trim() || '5 a 7 dias úteis';

  const estadoDestino = document.getElementById('estado_destino')?.value || (calc.estado_destino || 'PR');
  const valorFrete = parseFloat(document.getElementById('valor_frete')?.value) || (calc.valor_frete || 0);
  const pistas = parseInt(document.getElementById('pistas')?.value) || (calc.pistas || 1);
  const quantidadePorRolo = parseInt(document.getElementById('quantidade_por_rolo')?.value) || (calc.quantidade_por_rolo || 0);
  const comissaoAgencia = parseFloat(document.getElementById('comissao_agencia')?.value) || (calc.comissao_agencia || 0);

  const dados = {
    numero_orcamento: state.editandoOrcamentoNumero || 'Cotação Rápida',
    cliente_nome: cliente,
    cliente_contato: clienteContato,
    cliente_telefone: document.getElementById('cliente_telefone')?.value.trim() || '',
    cliente_telefone2: document.getElementById('cliente_telefone2')?.value.trim() || '',
    vendedor: document.getElementById('vendedor')?.value || (state.vendedorAtivo || 'Representante'),
    descricao_produto: descricao,
    material_nome: calc.material_nome,
    tiragem: calc.tiragem,
    altura_mm: calc.altura_mm,
    largura_mm: calc.largura_mm,
    qtd_modelos: calc.qtd_modelos,
    pistas: pistas,
    quantidade_por_rolo: quantidadePorRolo,
    comissao_agencia: comissaoAgencia,
    laminacao: calc.laminacao,
    verniz: calc.verniz,
    hot_stamping: calc.hot_stamping,
    serigrafia: calc.serigrafia,
    itens: calc.itens || coletarTodosItensDoFormulario(true),
    fornecedor_vencedor: (calc.recomendado || calc.vencedor) ? (calc.recomendado || calc.vencedor).fornecedor_nome : '-',
    fornecedor_recomendado: (calc.recomendado || calc.vencedor) ? (calc.recomendado || calc.vencedor).fornecedor_nome : '-',
    estado_destino: estadoDestino,
    aliquota_icms: calc.aliquota_icms || 0,
    valor_frete: valorFrete,
    subtotal_produtos: calc.subtotal_produtos || 0,
    valor_icms: calc.valor_icms || 0,
    valor_total: calc.valor_total,
    valor_por_rotulo: calc.valor_por_rotulo,
    condicoes_pagamento: cond,
    prazo_entrega: prazo,
    data_criacao: new Date().toISOString()
  };

  copiarTextoProposta(dados);
};

function copiarTextoProposta(orc) {
  const contatoLinha = orc.cliente_contato ? `At.: ${orc.cliente_contato}\n` : '';
  const fones = [orc.cliente_telefone, orc.cliente_telefone2].filter(Boolean).map(formatarTelefoneInput);
  const foneLinha = fones.length > 0 ? `Fone: ${fones.join(' / ')}\n` : '';

  const numOsWhats = orc.numero_os || (orc.id ? `OS-${String(orc.id).padStart(4, '0')}` : '');
  const linhaOsWhats = numOsWhats ? `OS N°: ${numOsWhats}\n` : '';

  const caPctWhats = formatarPercentualCA(orc.comissao_agencia);
  const linhaCaWhats = caPctWhats ? `\nComissão de Agência (CA): ${caPctWhats}` : '';

  const listaItens = (Array.isArray(orc.itens) && orc.itens.length > 0) ? orc.itens : [{
    descricao_produto: orc.descricao_produto,
    largura_mm: orc.largura_mm,
    altura_mm: orc.altura_mm,
    tiragem: orc.tiragem,
    qtd_modelos: orc.qtd_modelos || orc.quantidade_modelos || 1,
    pistas: orc.pistas || 1,
    quantidade_por_rolo: orc.quantidade_por_rolo || 0,
    laminacao: Boolean(orc.laminacao),
    verniz: Boolean(orc.verniz),
    hot_stamping: Boolean(orc.hot_stamping),
    serigrafia: Boolean(orc.serigrafia)
  }];

  let blocoItensWhats = '';
  if (listaItens.length === 1) {
    const it = listaItens[0];
    let acab = [];
    if (it.laminacao) acab.push('Laminação');
    if (it.verniz) acab.push('Verniz');
    if (it.hot_stamping) acab.push('Hot Stamping');
    if (it.serigrafia) acab.push('Serigrafia');
    const acabTexto = acab.length > 0 ? acab.join(', ') : 'Nenhum (Padrão)';
    const qtdRoloVal = parseInt(it.quantidade_por_rolo) || 0;
    const linhaRoloWhats = qtdRoloVal > 0 ? `\nQuantidade por Rolo: ${formatarNumero(qtdRoloVal, 0)}` : '';
    blocoItensWhats = `Produto: ${it.descricao_produto || orc.descricao_produto}
----------------------------------------
Material: ${orc.material_nome}
Dimensões: ${it.largura_mm}x${it.altura_mm}mm
Tiragem: ${formatarNumero(it.tiragem, 0)} rótulos
Quantidade de Modelos: ${it.qtd_modelos || it.quantidade_modelos || 1}
Quantidade de Pistas: ${it.pistas || 1}${linhaRoloWhats}${linhaCaWhats}
Acabamentos: ${acabTexto}`;
  } else {
    const linhasItens = listaItens.map((it, idx) => {
      const numStr = String(idx + 1).padStart(2, '0');
      let acab = [];
      if (it.laminacao) acab.push('Laminação');
      if (it.verniz) acab.push('Verniz');
      if (it.hot_stamping) acab.push('Hot Stamping');
      if (it.serigrafia) acab.push('Serigrafia');
      const acabTexto = acab.length > 0 ? acab.join(', ') : 'Nenhum (Padrão)';
      const qtdRoloVal = parseInt(it.quantidade_por_rolo) || 0;
      const linhaRoloItem = qtdRoloVal > 0 ? `\nQuantidade por Rolo: ${formatarNumero(qtdRoloVal, 0)}` : '';
      return `*Item ${numStr}: ${it.descricao_produto || 'Rótulo'}*
Dimensões: ${it.largura_mm}x${it.altura_mm}mm
Tiragem: ${formatarNumero(it.tiragem, 0)} rótulos
Quantidade de Modelos: ${it.qtd_modelos || it.quantidade_modelos || 1}
Quantidade de Pistas: ${it.pistas || 1}${linhaRoloItem}
Acabamentos: ${acabTexto}`;
    }).join('\n----------------------------------------\n');

    blocoItensWhats = `Material: ${orc.material_nome}${linhaCaWhats}
----------------------------------------
${linhasItens}`;
  }

  const texto = 
`*VETRA - PROPOSTA COMERCIAL*
${linhaOsWhats}Orçamento N°: ${orc.numero_orcamento || 'Novo Orçamento'}
Data: ${formatarDataBrasileira(orc.data_criacao)}
----------------------------------------
Cliente: ${orc.cliente_nome || 'Cliente'}
${contatoLinha}${foneLinha}${blocoItensWhats}
----------------------------------------
*VALOR TOTAL: ${formatarMoeda(orc.valor_total)}*
----------------------------------------
Condições de Pagamento: ${orc.condicoes_pagamento || '28 dias'}
Prazo de Entrega: Estabelecido após aprovação da arte final
Validade da Proposta: 15 dias
----------------------------------------
Vetra - Precificação Industrial
Representante: ${orc.vendedor || 'Comercial'}
contato@vetra.app | www.vetra.app`;

  copiarTextoParaAreaTransferencia(texto);
}

// ============================================================================
// DOWNLOAD E VISUALIZAÇÃO DE PROPOSTA EM PDF (RECONSTRUÍDO DO ZERO)
// ============================================================================

/**
 * Monta a query string autenticada padronizada (unificada para Admin e Vendedor).
 */
function construirQueryStringPadrao() {
  const token = state.authToken || state.adminToken || sessionStorage.getItem('vetra_auth_token') || sessionStorage.getItem('vetra_admin_token') || '';
  const adminToken = state.adminToken || sessionStorage.getItem('vetra_admin_token') || token;
  const vendedor = state.vendedorAtivo || (state.usuarioLogado && state.usuarioLogado.nome) || localStorage.getItem('vetra_vendedor_ativo') || '';

  const q = [];
  if (token) q.push('auth_token=' + encodeURIComponent(token));
  if (adminToken) q.push('admin_token=' + encodeURIComponent(adminToken));
  if (vendedor) q.push('vendedor=' + encodeURIComponent(vendedor));
  q.push('admin=1');
  q.push('t=' + Date.now());
  return q.join('&');
}

/**
 * Dispara o download nativo de um arquivo via Blob ou HTTP attachment no navegador ou WebView2.
 */
function iniciarDownloadNativo(url, nomeArquivoSugerido, blobDireto = null) {
  if (blobDireto && typeof URL !== 'undefined' && typeof URL.createObjectURL === 'function') {
    try {
      const blobUrl = URL.createObjectURL(blobDireto);
      const a = document.createElement('a');
      a.href = blobUrl;
      a.download = nomeArquivoSugerido || 'Proposta_Vetra.pdf';
      a.style.display = 'none';
      document.body.appendChild(a);
      a.click();
      setTimeout(() => {
        if (a.parentNode) a.parentNode.removeChild(a);
        URL.revokeObjectURL(blobUrl);
      }, 2000);
      return;
    } catch (eBlob) {
      console.warn('Fallback para download via URL:', eBlob);
    }
  }

  try {
    const a = document.createElement('a');
    a.href = url;
    if (nomeArquivoSugerido) a.download = nomeArquivoSugerido;
    a.style.display = 'none';
    document.body.appendChild(a);
    a.click();
    setTimeout(() => {
      if (a.parentNode) a.parentNode.removeChild(a);
    }, 1000);
  } catch (err) {
    let iframe = document.getElementById('mp-iframe-download');
    if (!iframe) {
      iframe = document.createElement('iframe');
      iframe.id = 'mp-iframe-download';
      iframe.style.display = 'none';
      iframe.style.width = '0';
      iframe.style.height = '0';
      iframe.style.border = 'none';
      document.body.appendChild(iframe);
    }
    iframe.src = url;
  }
}

/**
 * Baixa a proposta comercial oficial em PDF de um orçamento já salvo no banco de dados.
 */
window.baixarPdfOrcamento = async function(id) {
  if (!id) return;
  if (state.gerandoPdfEmAndamento) return;
  state.gerandoPdfEmAndamento = true;

  mostrarToast('Gerando proposta comercial em PDF, aguarde...', 'info', 25000);

  try {
    const vendedor = state.vendedorAtivo || (state.usuarioLogado && state.usuarioLogado.nome) || '';
    const queryString = construirQueryStringPadrao();
    const downloadUrl = `/api/orcamentos/${id}/pdf?${queryString}`;
    let filename = `Proposta_Vetra_${id}.pdf`;

    // 1. Camada 1: Cliente Desktop Nativo atualizado (Vetra.exe via pywebview API)
    if (window.pywebview && window.pywebview.api && typeof window.pywebview.api.salvar_pdf_base64 === 'function') {
      try {
        const res = await fetch(`/api/orcamentos/${id}/pdf?base64=1&${queryString}`, {
          headers: getAuthHeaders()
        });
        if (res.ok) {
          const data = await res.json();
          if (data.sucesso && data.pdf_base64) {
            const salvou = await window.pywebview.api.salvar_pdf_base64(data.pdf_base64, data.filename || filename);
            if (salvou && salvou.sucesso) {
              mostrarToast('PDF salvo com sucesso!', 'success');
              return;
            } else if (salvou && salvou.cancelado) {
              mostrarToast('Salvamento do PDF cancelado.', 'info');
              return;
            }
          }
        }
      } catch (eNative) {
        console.warn('Tentando camada 2 de salvamento:', eNative);
      }
    }

    // 2. Camada 2: Diálogo Nativo do Windows via Servidor Local (funciona mesmo em executáveis antigos na estação)
    try {
      const resLocal = await fetch(`/api/orcamentos/salvar-pdf-local?${queryString}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify({
          id: id,
          vendedor: vendedor,
          admin: 1
        })
      });
      if (resLocal.ok) {
        const dataLocal = await resLocal.json();
        if (dataLocal.sucesso && dataLocal.salvo_local) {
          mostrarToast('PDF salvo com sucesso!', 'success');
          return;
        } else if (dataLocal.cancelado) {
          mostrarToast('Salvamento do PDF cancelado.', 'info');
          return;
        }
      }
    } catch (eLocal) {
      console.warn('Tentando camada 3 de salvamento:', eLocal);
    }

    // 3. Camada 3: Fluxo HTTP padronizado via Blob para navegadores web em qualquer estação
    const resCheck = await fetch(downloadUrl, { headers: getAuthHeaders() });
    if (!resCheck.ok) {
      let msgErro = `Erro ao gerar PDF (HTTP ${resCheck.status})`;
      try {
        const jErr = await resCheck.json();
        if (jErr && jErr.erro) msgErro = jErr.erro;
      } catch (e) {}
      mostrarToast(msgErro, 'error');
      return;
    }

    const disp = resCheck.headers.get('Content-Disposition') || '';
    const matchFn = disp.match(/filename="?([^"]+)"?/i);
    if (matchFn && matchFn[1]) {
      filename = matchFn[1];
    }
    const blobPdf = await resCheck.blob();
    iniciarDownloadNativo(downloadUrl, filename, blobPdf);
    mostrarToast('PDF gerado e baixado com sucesso!', 'success');
  } catch (err) {
    console.error('Erro ao salvar PDF:', err);
    mostrarToast('Erro ao gerar o arquivo PDF.', 'error');
  } finally {
    state.gerandoPdfEmAndamento = false;
  }
};

/**
 * Baixa a proposta comercial oficial em PDF da simulação atual (mesmo sem salvar no banco).
 */
window.baixarPdfCalculoAtual = async function() {
  if (!state.ultimoCalculo) {
    mostrarToast('Preencha os dados do orçamento no simulador primeiro', 'error');
    return;
  }

  // Se já estiver editando um orçamento existente salvo e sem alterações pendentes, baixa diretamente por ID
  if (state.editandoOrcamentoId && !state.orcamentoModificado) {
    await window.baixarPdfOrcamento(state.editandoOrcamentoId);
    return;
  }

  if (state.gerandoPdfEmAndamento) return;

  const calc = state.ultimoCalculo;
  const cliente = document.getElementById('cliente_nome')?.value.trim() || 'Cliente';
  const clienteContato = document.getElementById('cliente_contato')?.value.trim() || '';

  if (!clienteContato) {
    mostrarToast('Por favor, informe o Nome do Comprador / Contato.', 'error');
    document.getElementById('cliente_contato')?.focus();
    return;
  }

  state.gerandoPdfEmAndamento = true;
  mostrarToast('Gerando proposta comercial em PDF, aguarde...', 'info', 25000);

  const descricao = document.getElementById('descricao_produto')?.value.trim() || 'Rótulo Personalizado';
  const cond = document.getElementById('condicoes_pagamento')?.value.trim() || '28 dias';
  const prazo = document.getElementById('prazo_entrega')?.value.trim() || '5 a 7 dias úteis';

  const estadoDestino = document.getElementById('estado_destino')?.value || (calc.estado_destino || 'PR');
  const valorFrete = parseFloat(document.getElementById('valor_frete')?.value) || (calc.valor_frete || 0);
  const pistas = parseInt(document.getElementById('pistas')?.value) || (calc.pistas || 1);
  const quantidadePorRolo = parseInt(document.getElementById('quantidade_por_rolo')?.value) || (calc.quantidade_por_rolo || 0);
  const comissaoAgencia = parseFloat(document.getElementById('comissao_agencia')?.value) || (calc.comissao_agencia || 0);

  const dados = {
    numero_orcamento: state.editandoOrcamentoNumero || 'Cotação Rápida',
    cliente_nome: cliente,
    cliente_contato: clienteContato,
    cliente_telefone: document.getElementById('cliente_telefone')?.value.trim() || '',
    cliente_telefone2: document.getElementById('cliente_telefone2')?.value.trim() || '',
    vendedor: document.getElementById('vendedor')?.value || (state.vendedorAtivo || 'Representante'),
    descricao_produto: descricao,
    material_id: calc.material_id,
    material_nome: calc.material_nome,
    area_total_m2: calc.area_total_m2,
    tiragem: calc.tiragem,
    altura_mm: calc.altura_mm,
    largura_mm: calc.largura_mm,
    qtd_modelos: calc.qtd_modelos,
    pistas: pistas,
    quantidade_por_rolo: quantidadePorRolo,
    comissao_agencia: comissaoAgencia,
    laminacao: calc.laminacao,
    verniz: calc.verniz,
    hot_stamping: calc.hot_stamping,
    serigrafia: calc.serigrafia,
    itens: calc.itens || coletarTodosItensDoFormulario(true),
    fornecedor_recomendado: (calc.recomendado || calc.vencedor) ? (calc.recomendado || calc.vencedor).fornecedor_nome : '-',
    estado_destino: estadoDestino,
    aliquota_icms: calc.aliquota_icms || 0,
    valor_frete: valorFrete,
    subtotal_produtos: calc.subtotal_produtos || 0,
    valor_icms: calc.valor_icms || 0,
    valor_total: calc.valor_total,
    valor_por_rotulo: calc.valor_por_rotulo,
    condicoes_pagamento: cond,
    prazo_entrega: prazo,
    data_criacao: new Date().toISOString()
  };

  try {
    // 1. Camada 1: Cliente Desktop Nativo atualizado (Vetra.exe via pywebview API)
    if (window.pywebview && window.pywebview.api && typeof window.pywebview.api.salvar_pdf_base64 === 'function') {
      try {
        const resPdf = await fetch('/api/orcamentos/gerar-pdf?base64=1', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...getAuthHeaders()
          },
          body: JSON.stringify({ ...dados, retornar_base64: true })
        });
        if (resPdf.ok) {
          const dataPdf = await resPdf.json();
          if (dataPdf.sucesso && dataPdf.pdf_base64) {
            const salvou = await window.pywebview.api.salvar_pdf_base64(dataPdf.pdf_base64, dataPdf.filename);
            if (salvou && salvou.sucesso) {
              mostrarToast('PDF salvo com sucesso!', 'success');
              return;
            } else if (salvou && salvou.cancelado) {
              mostrarToast('Salvamento do PDF cancelado.', 'info');
              return;
            }
          }
        }
      } catch (eNative) {
        console.warn('Tentando camada 2 de salvamento:', eNative);
      }
    }

    // 2. Camada 2: Diálogo Nativo do Windows via Servidor Local (funciona mesmo em executáveis antigos na estação)
    try {
      const resLocal = await fetch('/api/orcamentos/salvar-pdf-local', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          ...getAuthHeaders()
        },
        body: JSON.stringify(dados)
      });
      if (resLocal.ok) {
        const dataLocal = await resLocal.json();
        if (dataLocal.sucesso && dataLocal.salvo_local) {
          mostrarToast('PDF salvo com sucesso!', 'success');
          return;
        } else if (dataLocal.cancelado) {
          mostrarToast('Salvamento do PDF cancelado.', 'info');
          return;
        }
      }
    } catch (eLocal) {
      console.warn('Tentando camada 3 de salvamento:', eLocal);
    }

    // 3. Camada 3: Obter URL de download temporário via token seguro e baixar Blob diretamente
    const res = await fetch('/api/orcamentos/token-download-pdf', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        ...getAuthHeaders()
      },
      body: JSON.stringify(dados)
    });

    if (!res.ok) {
      let msg = `Não foi possível gerar a proposta (HTTP ${res.status})`;
      try {
        const errJson = await res.json();
        if (errJson && errJson.erro) msg = errJson.erro;
      } catch (e) {}
      mostrarToast(msg, 'error');
      return;
    }

    const info = await res.json();
    if (!info.sucesso || !info.download_url) {
      mostrarToast(info.erro || 'Falha ao preparar o arquivo PDF.', 'error');
      return;
    }

    let blobSim = null;
    let filenameSim = info.filename || 'Proposta_Vetra.pdf';
    try {
      const resBlob = await fetch(info.download_url, { headers: getAuthHeaders() });
      if (resBlob.ok) {
        const disp = resBlob.headers.get('Content-Disposition') || '';
        const matchFn = disp.match(/filename="?([^"]+)"?/i);
        if (matchFn && matchFn[1]) filenameSim = matchFn[1];
        blobSim = await resBlob.blob();
      }
    } catch (eBlob) {}

    iniciarDownloadNativo(info.download_url, filenameSim, blobSim);
    mostrarToast('PDF gerado e baixado com sucesso!', 'success');
  } catch (err) {
    console.error('Erro ao baixar proposta:', err);
    mostrarToast('Erro de conexão ao baixar a proposta.', 'error');
  } finally {
    state.gerandoPdfEmAndamento = false;
  }
};

/**
 * Baixa o PDF a partir do modal de visualização de proposta.
 */
window.baixarPdfPropostaModal = async function() {
  if (!state.orcamentoVisualizado) {
    mostrarToast('Nenhum orçamento selecionado', 'error');
    return;
  }
  const orc = state.orcamentoVisualizado;
  if (orc.id && orc.id > 0) {
    await window.baixarPdfOrcamento(orc.id);
  } else {
    await window.baixarPdfCalculoAtual();
  }
};

/**
 * Imprime a proposta comercial atual usando a caixa de diálogo nativa de impressão do Windows.
 */
window.imprimirPropostaModal = function() {
  window.print();
};

/**
 * Abre a proposta comercial oficial em uma janela limpa pronta para visualização e impressão em tela cheia.
 */
window.visualizarPropostaNovaJanela = async function() {
  if (state.orcamentoVisualizado && state.orcamentoVisualizado.id) {
    const queryString = construirQueryStringPadrao();
    const url = `/api/orcamentos/${state.orcamentoVisualizado.id}/visualizar?${queryString}`;
    window.open(url, '_blank');
    return;
  }

  if (state.ultimoCalculo) {
    try {
      const calc = state.ultimoCalculo;
      const res = await fetch('/api/orcamentos/token-download-pdf', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...getAuthHeaders() },
        body: JSON.stringify(calc)
      });
      if (res.ok) {
        const info = await res.json();
        if (info.visualizar_url) {
          window.open(info.visualizar_url, '_blank');
          return;
        }
      }
    } catch (e) {}
  }

  // Fallback: aciona window.print diretamente
  window.print();
};

// ============================================================================
// ADMINISTRAÇÃO & CRUDS
// ============================================================================

window.fazerLoginAdmin = function() {
  abrirModalLogin();
  window.alternarPerfilLogin('admin');
};

// ----------------------------------------------------------------------------
// CRUD 1: MATERIAIS / MATRIZ DE PREÇO MATÉRIA
// ----------------------------------------------------------------------------

async function carregarMateriaisAdmin() {
  await carregarMateriais();
  const thead = document.getElementById('thead-materiais-admin');
  const tbody = document.getElementById('lista-materiais-admin-body');
  if (!thead || !tbody) return;

  // Montar cabeçalho dinâmico com todos os fornecedores (valores com impostos inclusos)
  let thFornecedores = state.fornecedores.map(f => `<th>${f.nome} (R$/m²)</th>`).join('');
  thead.innerHTML = `
    <tr>
      <th style="width: 85px;" class="text-center" title="Arraste as linhas para reordenar">Ordem ⠿</th>
      <th>Material (Nome)</th>
      <th>Nome Amigável</th>
      <th>Ref.</th>
      ${thFornecedores}
      <th>Status</th>
      <th class="text-center">Ações</th>
    </tr>
  `;

  tbody.innerHTML = '';
  if (state.materiais.length === 0) {
    tbody.innerHTML = `<tr><td colspan="${6 + state.fornecedores.length}" class="text-center py-3 text-muted">Nenhum material cadastrado.</td></tr>`;
    return;
  }

  state.materiais.forEach((m, index) => {
    const tr = document.createElement('tr');
    tr.className = 'draggable-material-row';
    tr.setAttribute('draggable', 'false');
    tr.setAttribute('data-material-id', String(m.id));

    let tdPrecos = state.fornecedores.map(f => {
      const preco = m.precos ? m.precos[f.id] : 0;
      if (preco && preco > 0) {
        return `<td><strong>${formatarMoeda(preco)}</strong></td>`;
      }
      return `<td class="text-muted">-</td>`;
    }).join('');

    tr.innerHTML = `
      <td class="text-center drag-column" style="white-space: nowrap;">
        <span class="drag-handle" title="Clique e arraste este ícone ⠿ para reordenar a sequência">⠿</span>
        <span class="badge material-ordem-badge" style="background: #e2e8f0; color: #334155; font-weight: bold; padding: 2px 7px; border-radius: 4px;">#${m.ordem || (index + 1)}</span>
      </td>
      <td><strong>${m.nome}</strong></td>
      <td>${m.nome_amigavel || '-'}</td>
      <td><code>${m.referencia || '-'}</code></td>
      ${tdPrecos}
      <td>${m.ativo ? '<span class="badge-winner">Ativo</span>' : '<span class="badge-none">Inativo</span>'}</td>
      <td class="text-center actions-cell">
        <button class="btn-icon" title="Editar Material e Preços" onclick="window.editarMaterialAdmin(${m.id})">${UI_ICONS.edit}</button>
        <button class="btn-icon text-danger" title="Excluir Material" onclick="window.excluirMaterialAdmin(${m.id})">${UI_ICONS.trash}</button>
      </td>
    `;
    tbody.appendChild(tr);
  });

  // Ativar interatividade de arrastar e soltar (Drag and Drop) estritamente pela alça ⠿
  configurarDragAndDropMateriais(tbody);
}

function configurarDragAndDropMateriais(tbody) {
  let draggedRow = null;
  let handleActive = false;

  tbody.querySelectorAll('.draggable-material-row').forEach(row => {
    row.setAttribute('draggable', 'false');

    const handle = row.querySelector('.drag-handle');
    if (handle) {
      handle.addEventListener('mousedown', () => {
        handleActive = true;
        row.setAttribute('draggable', 'true');
      });
      handle.addEventListener('touchstart', () => {
        handleActive = true;
        row.setAttribute('draggable', 'true');
      }, { passive: true });
    }

    row.addEventListener('dragstart', (e) => {
      // Permitir arrasto ESTRITAMENTE quando iniciado pela box do ícone ⠿ (.drag-handle)
      if (!handleActive) {
        e.preventDefault();
        return false;
      }
      draggedRow = row;
      e.dataTransfer.effectAllowed = 'move';
      e.dataTransfer.setData('text/plain', row.getAttribute('data-material-id') || '');
      setTimeout(() => {
        if (draggedRow) draggedRow.classList.add('dragging');
      }, 0);
    });

    row.addEventListener('dragover', (e) => {
      e.preventDefault();
      e.dataTransfer.dropEffect = 'move';
      if (!draggedRow || draggedRow === row) return;

      const bounding = row.getBoundingClientRect();
      const offset = e.clientY - bounding.top;
      const isAfter = offset > bounding.height / 2;

      if (isAfter) {
        if (row.nextSibling !== draggedRow) {
          tbody.insertBefore(draggedRow, row.nextSibling);
        }
      } else {
        if (row !== draggedRow) {
          tbody.insertBefore(draggedRow, row);
        }
      }
    });

    row.addEventListener('dragend', async () => {
      handleActive = false;
      row.setAttribute('draggable', 'false');
      if (draggedRow) {
        draggedRow.classList.remove('dragging');
      }
      draggedRow = null;

      // Atualizar visualmente os números das posições (#1, #2, #3...)
      const currentRows = Array.from(tbody.querySelectorAll('.draggable-material-row'));
      currentRows.forEach((r, idx) => {
        const badge = r.querySelector('.material-ordem-badge');
        if (badge) badge.textContent = `#${idx + 1}`;
      });

      // Coletar nova lista de IDs ordenada
      const newIds = currentRows.map(r => parseInt(r.getAttribute('data-material-id'))).filter(id => !isNaN(id));
      const oldIds = state.materiais.map(m => m.id);

      // Salvar apenas se a ordem realmente tiver mudado
      const mudou = newIds.length === oldIds.length && newIds.some((id, idx) => id !== oldIds[idx]);
      if (mudou) {
        await salvarNovaOrdemMateriais(newIds);
      }
    });
  });

  const limparEstadoArrasto = () => {
    handleActive = false;
    tbody.querySelectorAll('.draggable-material-row').forEach(r => {
      if (!r.classList.contains('dragging')) {
        r.setAttribute('draggable', 'false');
      }
    });
  };

  document.removeEventListener('mouseup', limparEstadoArrasto);
  document.addEventListener('mouseup', limparEstadoArrasto);
}

async function salvarNovaOrdemMateriais(newIds) {
  try {
    const res = await fetch('/api/materiais/reordenar', {
      method: 'PUT',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ ids: newIds })
    });
    const data = await res.json();
    if (data.sucesso) {
      // Reordenar o array em memória para refletir a nova sequência
      const matMap = {};
      state.materiais.forEach(m => { matMap[m.id] = m; });
      state.materiais = newIds.map((id, idx) => {
        const m = matMap[id];
        if (m) m.ordem = idx + 1;
        return m;
      }).filter(Boolean);

      // Atualizar o seletor de materiais dos vendedores em tempo real
      await carregarMateriais();
      mostrarToast('Ordem dos materiais reorganizada com sucesso!');
    } else {
      mostrarToast(data.erro || 'Erro ao reorganizar materiais', 'error');
      await carregarMateriaisAdmin();
    }
  } catch (e) {
    console.error('Erro ao reordenar materiais:', e);
    mostrarToast('Erro de comunicação ao reordenar materiais', 'error');
    await carregarMateriaisAdmin();
  }
}

window.moverMaterialAdmin = async function(id, direcao) {
  try {
    const res = await fetch(`/api/materiais/${id}/mover`, {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ direcao: direcao })
    });
    const data = await res.json();
    if (data.sucesso) {
      await carregarMateriaisAdmin();
      mostrarToast(data.mensagem || 'Sequência do material atualizada!');
    } else {
      mostrarToast(data.erro || 'Erro ao alterar sequência', 'error');
    }
  } catch (e) {
    console.error('Erro ao mover material:', e);
    mostrarToast('Erro de conexão ao reordenar material', 'error');
  }
};

function abrirModalNovoMaterial() {
  document.getElementById('modal-material-titulo').textContent = 'Novo Material (Preço Matéria)';
  document.getElementById('mat-id').value = '';
  document.getElementById('mat-nome').value = '';
  document.getElementById('mat-referencia').value = '';
  document.getElementById('mat-nome-amigavel').value = '';
  document.getElementById('mat-ordem').value = (state.materiais.length + 1);
  document.getElementById('mat-ativo').value = '1';
  document.getElementById('mat-obs').value = '';

  renderizarInputsPrecosFornecedores({});
  abrirModal('modal-material');
}

window.editarMaterialAdmin = function(id) {
  const m = state.materiais.find(item => item.id === id);
  if (!m) return;

  document.getElementById('modal-material-titulo').textContent = `Editar Material: ${m.nome}`;
  document.getElementById('mat-id').value = m.id;
  document.getElementById('mat-nome').value = m.nome;
  document.getElementById('mat-referencia').value = m.referencia || '';
  document.getElementById('mat-nome-amigavel').value = m.nome_amigavel || '';
  document.getElementById('mat-ordem').value = m.ordem || 1;
  document.getElementById('mat-ativo').value = m.ativo ? '1' : '0';
  document.getElementById('mat-obs').value = m.observacoes || '';

  renderizarInputsPrecosFornecedores(m.precos || {});
  abrirModal('modal-material');
};

function renderizarInputsPrecosFornecedores(precosMap) {
  const container = document.getElementById('container-precos-fornecedores');
  if (!container) return;

  container.innerHTML = '';
  state.fornecedores.forEach(f => {
    const val = precosMap[f.id] !== undefined ? precosMap[f.id] : 0.0;
    const div = document.createElement('div');
    div.className = 'preco-forn-item';
    div.innerHTML = `
      <label for="preco_forn_${f.id}">${f.nome}</label>
      <input type="number" id="preco_forn_${f.id}" data-fornecedor-id="${f.id}" step="0.01" min="0" value="${val}" placeholder="0.00">
    `;
    container.appendChild(div);
  });
}

window.salvarMaterial = async function() {
  const id = document.getElementById('mat-id').value;
  const nome = document.getElementById('mat-nome').value.trim();
  const ref = document.getElementById('mat-referencia').value.trim();
  const amigavel = document.getElementById('mat-nome-amigavel').value.trim();
  const ordem = parseInt(document.getElementById('mat-ordem').value) || 0;
  const ativo = parseInt(document.getElementById('mat-ativo').value) || 1;
  const obs = document.getElementById('mat-obs').value.trim();

  if (!nome) {
    mostrarToast('Nome do material é obrigatório', 'error');
    return;
  }

  // Coletar preços de cada fornecedor
  const precos = {};
  document.querySelectorAll('#container-precos-fornecedores input').forEach(inp => {
    const fId = inp.getAttribute('data-fornecedor-id');
    const val = parseFloat(inp.value) || 0.0;
    precos[fId] = val;
  });

  const payload = {
    nome: nome,
    referencia: ref,
    nome_amigavel: amigavel,
    ordem: ordem,
    ativo: ativo,
    observacoes: obs,
    precos: precos
  };

  try {
    let res, data;
    if (id) {
      res = await fetch(`/api/materiais/${id}`, {
        method: 'PUT',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
    } else {
      res = await fetch('/api/materiais', {
        method: 'POST',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
    }
    data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      fecharModal('modal-material');
      await carregarMateriaisAdmin();
      executarCalculoLive();
    } else {
      mostrarToast(data.erro || 'Erro ao salvar material', 'error');
    }
  } catch (e) {
    console.error('Erro ao salvar material:', e);
  }
};

window.excluirMaterialAdmin = async function(id) {
  const m = state.materiais.find(item => item.id === id);
  const confirmado = await vetraConfirm({
    titulo: 'Excluir Material',
    mensagem: `Deseja realmente excluir o material "${m ? m.nome : ''}"?\n\nOs preços vinculados na matriz serão removidos.`,
    textoConfirmar: 'Excluir',
    textoCancelar: 'Cancelar',
    variante: 'danger'
  });
  if (!confirmado) return;

  try {
    const res = await fetch(`/api/materiais/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    const data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      await carregarMateriaisAdmin();
      executarCalculoLive();
    } else {
      mostrarToast(data.erro || 'Erro ao excluir material', 'error');
    }
  } catch (e) {
    console.error('Erro ao excluir material:', e);
  }
};

// ----------------------------------------------------------------------------
// CRUD 2: FORNECEDORES
// ----------------------------------------------------------------------------

async function carregarFornecedoresAdmin() {
  await carregarFornecedores();
  const tbody = document.getElementById('lista-fornecedores-admin-body');
  if (!tbody) return;

  tbody.innerHTML = '';
  state.fornecedores.forEach(f => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td><strong>${f.nome}</strong></td>
      <td>${f.contato || '-'}</td>
      <td>${f.telefone || '-'}</td>
      <td>${f.email || '-'}</td>
      <td>${f.ativo ? '<span class="badge-winner">Ativo</span>' : '<span class="badge-none">Inativo</span>'}</td>
      <td class="text-center actions-cell">
        <button class="btn-icon" title="Editar Fornecedor" onclick="window.editarFornecedorAdmin(${f.id})">${UI_ICONS.edit}</button>
        <button class="btn-icon text-danger" title="Excluir Fornecedor" onclick="window.excluirFornecedorAdmin(${f.id})">${UI_ICONS.trash}</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

function abrirModalNovoFornecedor() {
  document.getElementById('modal-fornecedor-titulo').textContent = 'Novo Fornecedor';
  document.getElementById('forn-id').value = '';
  document.getElementById('forn-nome').value = '';
  document.getElementById('forn-contato').value = '';
  document.getElementById('forn-telefone').value = '';
  document.getElementById('forn-email').value = '';
  document.getElementById('forn-obs').value = '';
  abrirModal('modal-fornecedor');
}

window.editarFornecedorAdmin = function(id) {
  const f = state.fornecedores.find(item => item.id === id);
  if (!f) return;

  document.getElementById('modal-fornecedor-titulo').textContent = `Editar Fornecedor: ${f.nome}`;
  document.getElementById('forn-id').value = f.id;
  document.getElementById('forn-nome').value = f.nome;
  document.getElementById('forn-contato').value = f.contato || '';
  document.getElementById('forn-telefone').value = formatarTelefoneInput(f.telefone || '');
  document.getElementById('forn-email').value = f.email || '';
  document.getElementById('forn-obs').value = f.observacoes || '';
  abrirModal('modal-fornecedor');
};

window.salvarFornecedor = async function() {
  const id = document.getElementById('forn-id').value;
  const nome = document.getElementById('forn-nome').value.trim();
  const contato = document.getElementById('forn-contato').value.trim();
  const telefone = document.getElementById('forn-telefone').value.trim();
  const email = document.getElementById('forn-email').value.trim();
  const obs = document.getElementById('forn-obs').value.trim();

  if (!nome) {
    mostrarToast('Nome do fornecedor é obrigatório', 'error');
    return;
  }

  const payload = {
    nome: nome,
    contato: contato,
    telefone: telefone,
    email: email,
    observacoes: obs
  };

  try {
    let res, data;
    if (id) {
      res = await fetch(`/api/fornecedores/${id}`, {
        method: 'PUT',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
    } else {
      res = await fetch('/api/fornecedores', {
        method: 'POST',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
    }
    data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      fecharModal('modal-fornecedor');
      await carregarFornecedoresAdmin();
      await carregarMateriais();
      executarCalculoLive();
    } else {
      mostrarToast(data.erro || 'Erro ao salvar fornecedor', 'error');
    }
  } catch (e) {
    console.error('Erro:', e);
  }
};

window.excluirFornecedorAdmin = async function(id) {
  const f = state.fornecedores.find(item => item.id === id);
  const confirmado = await vetraConfirm({
    titulo: 'Excluir Fornecedor',
    mensagem: `Deseja realmente excluir o fornecedor "${f ? f.nome : ''}"?\n\nEsta ação removerá o fornecedor da matriz de cotações.`,
    textoConfirmar: 'Excluir',
    textoCancelar: 'Cancelar',
    variante: 'danger'
  });
  if (!confirmado) return;

  try {
    const res = await fetch(`/api/fornecedores/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    const data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      await carregarFornecedoresAdmin();
      await carregarMateriais();
      executarCalculoLive();
    } else {
      mostrarToast(data.erro || 'Erro ao excluir fornecedor', 'error');
    }
  } catch (e) {
    console.error('Erro:', e);
  }
};

// ----------------------------------------------------------------------------
// CRUD 3: FAIXAS DE CUSTO DE MÁQUINA & ACABAMENTOS POR METRAGEM
// ----------------------------------------------------------------------------

async function carregarFaixasMaquinaAdmin() {
  await carregarFaixasMaquina();
  const tbody = document.getElementById('lista-faixas-maquina-body');
  if (!tbody) return;

  tbody.innerHTML = '';
  state.faixasMaquina.forEach(f => {
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td><strong>${f.descricao || `Até ${f.ate_m2} m²`}</strong></td>
      <td>Até ${formatarNumero(f.ate_m2, 1)} m²</td>
      <td><strong>${formatarMoeda(f.custo_m2)}</strong></td>
      <td><strong style="color: #0284c7;">${formatarMoeda(f.valor_fixo_maquina || 0)}</strong></td>
      <td>${formatarMoeda(f.custo_laminacao_m2 || 0)}</td>
      <td>${formatarMoeda(f.custo_verniz_m2 || 0)}</td>
      <td>${formatarMoeda(f.custo_hot_stamping_m2 || 0)}</td>
      <td>${formatarMoeda(f.custo_serigrafia_m2 || 0)}</td>
      <td class="text-center actions-cell">
        <button class="btn-icon" title="Editar Faixa" onclick="window.editarFaixaAdmin(${f.id})">${UI_ICONS.edit}</button>
        <button class="btn-icon text-danger" title="Excluir Faixa" onclick="window.excluirFaixaAdmin(${f.id})">${UI_ICONS.trash}</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

function abrirModalNovaFaixa() {
  document.getElementById('modal-faixa-titulo').textContent = 'Nova Faixa de Preços (Máquina & Acabamentos)';
  document.getElementById('faixa-id').value = '';
  document.getElementById('faixa-ate-m2').value = '';
  document.getElementById('faixa-custo-m2').value = '';
  const elFixo = document.getElementById('faixa-valor-fixo-maquina');
  if (elFixo) elFixo.value = '0.00';
  document.getElementById('faixa-custo-laminacao').value = '';
  document.getElementById('faixa-custo-verniz').value = '';
  document.getElementById('faixa-custo-hot').value = '';
  document.getElementById('faixa-custo-serigrafia').value = '';
  document.getElementById('faixa-descricao').value = '';
  abrirModal('modal-faixa');
}

window.editarFaixaAdmin = function(id) {
  const f = state.faixasMaquina.find(item => item.id === id);
  if (!f) return;

  document.getElementById('modal-faixa-titulo').textContent = `Editar Faixa: ${f.descricao || `Até ${f.ate_m2} m²`}`;
  document.getElementById('faixa-id').value = f.id;
  document.getElementById('faixa-ate-m2').value = f.ate_m2;
  document.getElementById('faixa-custo-m2').value = f.custo_m2;
  const elFixo = document.getElementById('faixa-valor-fixo-maquina');
  if (elFixo) elFixo.value = f.valor_fixo_maquina !== undefined ? f.valor_fixo_maquina : 0;
  document.getElementById('faixa-custo-laminacao').value = f.custo_laminacao_m2 !== undefined ? f.custo_laminacao_m2 : 0;
  document.getElementById('faixa-custo-verniz').value = f.custo_verniz_m2 !== undefined ? f.custo_verniz_m2 : 0;
  document.getElementById('faixa-custo-hot').value = f.custo_hot_stamping_m2 !== undefined ? f.custo_hot_stamping_m2 : 0;
  document.getElementById('faixa-custo-serigrafia').value = f.custo_serigrafia_m2 !== undefined ? f.custo_serigrafia_m2 : 0;
  document.getElementById('faixa-descricao').value = f.descricao || '';
  abrirModal('modal-faixa');
};

window.salvarFaixaMaquina = async function() {
  const id = document.getElementById('faixa-id').value;
  const ateM2 = parseFloat(document.getElementById('faixa-ate-m2').value);
  const custoM2 = parseFloat(document.getElementById('faixa-custo-m2').value);
  const valFixo = parseFloat(document.getElementById('faixa-valor-fixo-maquina')?.value) || 0;
  const custoLam = parseFloat(document.getElementById('faixa-custo-laminacao').value) || 0;
  const custoVer = parseFloat(document.getElementById('faixa-custo-verniz').value) || 0;
  const custoHot = parseFloat(document.getElementById('faixa-custo-hot').value) || 0;
  const custoSeri = parseFloat(document.getElementById('faixa-custo-serigrafia').value) || 0;
  const desc = document.getElementById('faixa-descricao').value.trim();

  if (isNaN(ateM2) || isNaN(custoM2) || ateM2 <= 0 || custoM2 <= 0) {
    mostrarToast('Preencha a metragem máxima e o custo de máquina com valores maiores que zero', 'error');
    return;
  }

  const payload = {
    ate_m2: ateM2,
    custo_m2: custoM2,
    valor_fixo_maquina: valFixo,
    custo_laminacao_m2: custoLam,
    custo_verniz_m2: custoVer,
    custo_hot_stamping_m2: custoHot,
    custo_serigrafia_m2: custoSeri,
    descricao: desc || `Até ${ateM2} m²`
  };

  try {
    let res, data;
    if (id) {
      res = await fetch(`/api/faixas-maquina/${id}`, {
        method: 'PUT',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
    } else {
      res = await fetch('/api/faixas-maquina', {
        method: 'POST',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
    }
    data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      fecharModal('modal-faixa');
      await carregarFaixasMaquinaAdmin();
      executarCalculoLive();
    } else {
      mostrarToast(data.erro || 'Erro ao salvar faixa', 'error');
    }
  } catch (e) {
    console.error('Erro:', e);
  }
};

window.excluirFaixaAdmin = async function(id) {
  const f = state.faixasMaquina.find(item => item.id === id);
  const confirmado = await vetraConfirm({
    titulo: 'Excluir Faixa de Preço',
    mensagem: `Deseja realmente excluir a faixa de ${f ? f.ate_m2 : ''} m²?\n\nA escala de custos de máquina será recalculada.`,
    textoConfirmar: 'Excluir',
    textoCancelar: 'Cancelar',
    variante: 'danger'
  });
  if (!confirmado) return;

  try {
    const res = await fetch(`/api/faixas-maquina/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    const data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      await carregarFaixasMaquinaAdmin();
      executarCalculoLive();
    } else {
      mostrarToast(data.erro || 'Erro ao excluir faixa', 'error');
    }
  } catch (e) {
    console.error('Erro:', e);
  }
};

// ----------------------------------------------------------------------------
// CRUD: LIMITES COMERCIAIS (METRAGEM E VALOR MÍNIMO)
// ----------------------------------------------------------------------------

async function carregarLimitesAdmin() {
  try {
    const res = await fetch('/api/limites?_t=' + Date.now(), { 
      headers: getAuthHeaders(),
      cache: 'no-store'
    });
    const data = await res.json();
    const minM2 = data.min_m2 !== undefined ? data.min_m2 : 5.0;
    const maxM2 = data.max_m2 !== undefined ? data.max_m2 : 101.0;

    const inpMin = document.getElementById('cfg_limite_min_m2');
    const inpMax = document.getElementById('cfg_limite_max_m2');
    if (inpMin) inpMin.value = minM2;
    if (inpMax) inpMax.value = maxM2;

    const hintMin = document.getElementById('hint-cfg-limite-min');
    if (hintMin) {
      hintMin.textContent = `Configurado atual: ${parseFloat(minM2).toFixed(1)} m² · Dispara aviso comercial no simulador caso a metragem calculada seja inferior.`;
    }
    const hintMax = document.getElementById('hint-cfg-limite-max');
    if (hintMax) {
      hintMax.textContent = `Configurado atual: ${parseFloat(maxM2).toFixed(1)} m² · Dispara aviso de metragem máxima no simulador (salvamento e PDF permanecem liberados ao vendedor).`;
    }

    const headerHint = document.getElementById('admin-limites-header-hint');
    if (headerHint) {
      headerHint.textContent = `Configure a metragem mínima recomendada e a barreira máxima para orçamentos automáticos (acima de ${parseFloat(maxM2).toFixed(1)} m² requer orçamento com o orçamentista).`;
    }
    const boxTitle = document.getElementById('admin-limite-max-box-title');
    if (boxTitle) {
      boxTitle.textContent = `Metragem Máxima Permitida (Barreira: ${parseFloat(maxM2).toFixed(1)} m²)`;
    }
  } catch (e) {
    console.error('Erro ao carregar limites:', e);
  }
}

window.salvarLimitesM2 = async function() {
  const minM2 = parseFloat(document.getElementById('cfg_limite_min_m2')?.value) || 5.0;
  const maxM2 = parseFloat(document.getElementById('cfg_limite_max_m2')?.value) || 101.0;

  if (minM2 <= 0 || maxM2 <= 0 || minM2 >= maxM2) {
    mostrarToast('O limite mínimo de metragem deve ser maior que zero e menor que o limite máximo.', 'error');
    return;
  }

  const payload = {
    limite_min_m2: minM2,
    limite_max_m2: maxM2
  };

  try {
    const res = await fetch('/api/limites', {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem || 'Limites comerciais atualizados com sucesso!');
      if (state.configuracoes) {
        state.configuracoes.limite_min_m2 = minM2;
        state.configuracoes.limite_max_m2 = maxM2;
      }
      await carregarLimitesAdmin();
      await carregarConfiguracoes();
      executarCalculoLive();
    } else {
      mostrarToast(data.erro || 'Erro ao salvar limites', 'error');
    }
  } catch (e) {
    console.error('Erro ao salvar limites:', e);
  }
};

// ----------------------------------------------------------------------------
// CRUD 4: ACABAMENTOS & PARÂMETROS
// ----------------------------------------------------------------------------

async function carregarParametrosAdmin() {
  await carregarConfiguracoes();
  const cfg = state.configuracoes;

  const elLam = document.getElementById('cfg_custo_laminacao_m2');
  const elVer = document.getElementById('cfg_custo_verniz_m2');
  const elHot = document.getElementById('cfg_custo_hot_stamping_m2');
  const elSeri = document.getElementById('cfg_custo_serigrafia_m2');
  const elPre = document.getElementById('cfg_custo_pre_impressao_modelo');
  const elFolga = document.getElementById('cfg_folga_padrao_mm');
  const elSenha = document.getElementById('cfg_senha_admin');

  if (elLam) elLam.value = cfg.custo_laminacao_m2 !== undefined && cfg.custo_laminacao_m2 !== null ? cfg.custo_laminacao_m2 : 2.80;
  if (elVer) elVer.value = cfg.custo_verniz_m2 !== undefined && cfg.custo_verniz_m2 !== null ? cfg.custo_verniz_m2 : 2.05;
  if (elHot) elHot.value = cfg.custo_hot_stamping_m2 !== undefined && cfg.custo_hot_stamping_m2 !== null ? cfg.custo_hot_stamping_m2 : 11.30;
  if (elSeri) elSeri.value = cfg.custo_serigrafia_m2 !== undefined && cfg.custo_serigrafia_m2 !== null ? cfg.custo_serigrafia_m2 : 2.05;
  if (elPre) elPre.value = cfg.custo_pre_impressao_modelo !== undefined && cfg.custo_pre_impressao_modelo !== null ? cfg.custo_pre_impressao_modelo : 10.00;
  if (elFolga) elFolga.value = cfg.folga_padrao_mm !== undefined && cfg.folga_padrao_mm !== null ? cfg.folga_padrao_mm : 10.0;
  if (elSenha) elSenha.value = cfg.senha_admin || 'admin123';
}

window.salvarParametros = async function() {
  const payload = {
    custo_laminacao_m2: parseFloat(document.getElementById('cfg_custo_laminacao_m2')?.value) || 2.80,
    custo_verniz_m2: parseFloat(document.getElementById('cfg_custo_verniz_m2')?.value) || 2.05,
    custo_hot_stamping_m2: parseFloat(document.getElementById('cfg_custo_hot_stamping_m2')?.value) || 11.30,
    custo_serigrafia_m2: parseFloat(document.getElementById('cfg_custo_serigrafia_m2')?.value) || 2.05,
    custo_pre_impressao_modelo: parseFloat(document.getElementById('cfg_custo_pre_impressao_modelo')?.value) || 10.00,
    folga_padrao_mm: parseFloat(document.getElementById('cfg_folga_padrao_mm')?.value) || 10.0,
    senha_admin: document.getElementById('cfg_senha_admin')?.value.trim() || 'admin123'
  };

  try {
    const res = await fetch('/api/configuracoes', {
      method: 'POST',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      await carregarConfiguracoes();
      await carregarParametrosAdmin();
      executarCalculoLive();
    } else {
      mostrarToast('Erro ao salvar parâmetros', 'error');
    }
  } catch (e) {
    console.error('Erro ao salvar parâmetros:', e);
  }
};

// ----------------------------------------------------------------------------
// CRUD 5: VENDEDORES
// ----------------------------------------------------------------------------

async function carregarVendedoresAdmin() {
  try {
    const res = await fetch('/api/vendedores?todos=1&_t=' + Date.now(), { 
      headers: getAuthHeaders(),
      cache: 'no-store'
    });
    const lista = await res.json();
    const tbody = document.getElementById('lista-vendedores-admin-body');
    if (!tbody) return;

    tbody.innerHTML = '';
    lista.forEach(v => {
      const tr = document.createElement('tr');
      const senhaVal = (v.senha || '123456').replace(/"/g, '&quot;');
      tr.innerHTML = `
        <td><strong>${v.nome}</strong></td>
        <td>${v.email || '-'}</td>
        <td>${v.telefone || '-'}</td>
        <td class="td-col-senha">
          <div class="senha-vend-container">
            <span id="senha-vend-span-${v.id}" class="senha-vend-valor" data-oculto="true" title="Senha protegida">••••••••</span>
            <button type="button" class="btn-toggle-senha-tabela" onclick="window.toggleRevelarSenhaVendedor(${v.id}, '${senhaVal}', this)" title="Ver senha">${UI_ICONS.eye}</button>
          </div>
        </td>
        <td class="text-center">${v.ativo ? '<span class="badge-winner">Ativo</span>' : '<span class="badge-none">Inativo</span>'}</td>
        <td class="text-center actions-cell">
          <button class="btn-icon" title="Editar Vendedor" onclick="window.editarVendedorAdmin(${v.id})">${UI_ICONS.edit}</button>
          <button class="btn-icon text-danger" title="Excluir Vendedor" onclick="window.excluirVendedorAdmin(${v.id})">${UI_ICONS.trash}</button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (e) {
    console.error('Erro ao carregar vendedores:', e);
  }
}

window.toggleRevelarSenhaVendedor = function(id, senha, btnEl) {
  const el = document.getElementById(`senha-vend-span-${id}`);
  if (!el) return;
  const btn = btnEl || (el.parentElement ? el.parentElement.querySelector('button') : null);
  const isOculto = el.getAttribute('data-oculto') !== 'false';
  if (isOculto) {
    el.textContent = senha;
    el.setAttribute('data-oculto', 'false');
    el.classList.add('senha-revelada');
    el.title = senha;
    if (btn) btn.title = 'Ocultar senha';
  } else {
    el.textContent = '••••••••';
    el.setAttribute('data-oculto', 'true');
    el.classList.remove('senha-revelada');
    el.title = 'Senha protegida';
    if (btn) btn.title = 'Ver senha';
  }
};

function abrirModalNovoVendedor() {
  document.getElementById('modal-vendedor-titulo').textContent = 'Novo Vendedor';
  document.getElementById('vend-id').value = '';
  document.getElementById('vend-nome').value = '';
  document.getElementById('vend-email').value = '';
  document.getElementById('vend-telefone').value = '';
  const sInput = document.getElementById('vend-senha');
  if (sInput) sInput.value = '123456';
  const hintS = document.getElementById('hint-vend-senha');
  if (hintS) hintS.textContent = 'Senha inicial padrão: 123456';
  const lblS = document.getElementById('lbl-vend-senha');
  if (lblS) lblS.textContent = 'Senha de Acesso *';
  document.getElementById('vend-ativo').value = '1';
  abrirModal('modal-vendedor');
}

window.editarVendedorAdmin = async function(id) {
  try {
    const res = await fetch('/api/vendedores?todos=1', { headers: getAuthHeaders() });
    const lista = await res.json();
    const v = lista.find(item => item.id === id);
    if (!v) return;

    document.getElementById('modal-vendedor-titulo').textContent = `Editar Vendedor: ${v.nome}`;
    document.getElementById('vend-id').value = v.id;
    document.getElementById('vend-nome').value = v.nome;
    document.getElementById('vend-email').value = v.email || '';
    document.getElementById('vend-telefone').value = formatarTelefoneInput(v.telefone || '');
    const sInput = document.getElementById('vend-senha');
    if (sInput) sInput.value = '';
    const hintS = document.getElementById('hint-vend-senha');
    if (hintS) hintS.textContent = 'Deixe em branco para manter a senha atual.';
    const lblS = document.getElementById('lbl-vend-senha');
    if (lblS) lblS.textContent = 'Nova Senha (opcional)';
    document.getElementById('vend-ativo').value = v.ativo ? '1' : '0';
    abrirModal('modal-vendedor');
  } catch (e) {
    console.error('Erro:', e);
  }
};

window.salvarVendedor = async function() {
  const id = document.getElementById('vend-id').value;
  const nome = document.getElementById('vend-nome').value.trim();
  const email = document.getElementById('vend-email').value.trim();
  const tel = document.getElementById('vend-telefone').value.trim();
  const senha = document.getElementById('vend-senha')?.value.trim() || '';
  const ativo = parseInt(document.getElementById('vend-ativo').value) || 1;

  if (!nome) {
    mostrarToast('Nome do vendedor é obrigatório', 'error');
    return;
  }

  const payload = {
    nome: nome,
    email: email,
    telefone: tel,
    ativo: ativo
  };

  if (!id) {
    payload.senha = senha || '123456';
  } else if (senha) {
    payload.senha = senha;
  }

  try {
    let res, data;
    if (id) {
      res = await fetch(`/api/vendedores/${id}`, {
        method: 'PUT',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
    } else {
      res = await fetch('/api/vendedores', {
        method: 'POST',
        headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
        body: JSON.stringify(payload)
      });
    }
    data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      fecharModal('modal-vendedor');
      await carregarVendedoresAdmin();
      await carregarVendedores();
    } else {
      mostrarToast(data.erro || 'Erro ao salvar vendedor', 'error');
    }
  } catch (e) {
    console.error('Erro:', e);
  }
};

window.excluirVendedorAdmin = async function(id) {
  const confirmado = await vetraConfirm({
    titulo: 'Excluir Vendedor',
    mensagem: 'Deseja realmente excluir este vendedor?\n\nEle perderá o acesso imediato ao sistema Vetra.',
    textoConfirmar: 'Excluir',
    textoCancelar: 'Cancelar',
    variante: 'danger'
  });
  if (!confirmado) return;
  try {
    const res = await fetch(`/api/vendedores/${id}`, {
      method: 'DELETE',
      headers: getAuthHeaders()
    });
    const data = await res.json();
    if (data.sucesso) {
      mostrarToast(data.mensagem);
      await carregarVendedoresAdmin();
      await carregarVendedores();
    } else {
      mostrarToast(data.erro || 'Erro ao excluir vendedor', 'error');
    }
  } catch (e) {
    console.error('Erro:', e);
  }
};

// ============================================================================
// ADMIN: GERENCIAMENTO DE ALÍQUOTAS DE ICMS POR ESTADO
// ============================================================================

async function carregarIcmsAdmin() {
  const tbody = document.getElementById('lista-icms-admin-body');
  if (!tbody) return;

  try {
    const res = await fetch('/api/icms-estados');
    const estados = await res.json();
    state.icmsEstados = Array.isArray(estados) ? estados : [];

    if (state.icmsEstados.length === 0) {
      tbody.innerHTML = '<tr><td colspan="5" class="text-center py-3 text-muted">Nenhum estado carregado.</td></tr>';
      return;
    }

    tbody.innerHTML = '';
    state.icmsEstados.forEach(est => {
      const tr = document.createElement('tr');
      const isPR = est.uf === 'PR';
      const is12 = est.aliquota === 12;
      const regra = isPR 
        ? 'Venda Interna (PR) (Interestadual 12%)' 
        : (is12 ? 'Sul / Sudeste (Interestadual 12%)' : 'Norte / Nordeste / Centro-Oeste / ES (Interestadual 7%)');

      tr.innerHTML = `
        <td><strong>${est.uf}</strong></td>
        <td>${est.nome}</td>
        <td><strong>${parseFloat(est.aliquota).toFixed(1)}%</strong></td>
        <td><span class="badge-subtle">${regra}</span></td>
        <td class="text-center">
          <button type="button" class="btn-action btn-sm btn-outline" onclick="window.abrirModalEditarIcms('${est.uf}', '${est.nome}', ${est.aliquota})">
            ${UI_ICONS.edit} Editar Alíquota
          </button>
        </td>
      `;
      tbody.appendChild(tr);
    });
  } catch (err) {
    console.error('Erro ao carregar ICMS por estado:', err);
    tbody.innerHTML = '<tr><td colspan="5" class="text-center text-danger py-3">Erro ao carregar lista de ICMS.</td></tr>';
  }
}

window.abrirModalEditarIcms = function(uf, nome, aliquota) {
  const modal = document.getElementById('modal-icms-estado');
  if (!modal) return;

  document.getElementById('edit-icms-uf').value = uf;
  document.getElementById('edit-icms-nome').value = `${uf} - ${nome}`;
  document.getElementById('edit-icms-aliquota').value = aliquota;
  document.getElementById('modal-icms-titulo').textContent = `Editar Alíquota de ICMS - ${uf}`;
  abrirModal('modal-icms-estado');
};

window.salvarIcmsEstadoAdmin = async function() {
  const uf = document.getElementById('edit-icms-uf').value;
  const aliquota = parseFloat(document.getElementById('edit-icms-aliquota').value);

  if (isNaN(aliquota) || aliquota < 0) {
    mostrarToast('Por favor, informe uma alíquota válida maior ou igual a zero.', 'error');
    return;
  }

  try {
    const res = await fetch(`/api/icms-estados/${uf}`, {
      method: 'PUT',
      headers: getAuthHeaders({ 'Content-Type': 'application/json' }),
      body: JSON.stringify({ aliquota: aliquota })
    });

    const data = await res.json();
    if (res.status === 403) {
      mostrarToast(data.erro || 'Acesso negado: apenas administradores podem alterar alíquotas.', 'error');
      return;
    }

    if (data.sucesso) {
      mostrarToast(data.mensagem || `Alíquota de ICMS para ${uf} atualizada com sucesso!`);
      fecharModal('modal-icms-estado');
      await carregarIcmsAdmin();
      await carregarSelectEstados();
      executarCalculoLive();
    } else {
      mostrarToast(data.erro || 'Erro ao atualizar alíquota.', 'error');
    }
  } catch (err) {
    console.error('Erro ao salvar ICMS:', err);
    mostrarToast('Erro de conexão ao salvar alíquota.', 'error');
  }
};

// ----------------------------------------------------------------------------
// Histórico de Alterações do Admin (Auditoria com Antes e Depois)
// ----------------------------------------------------------------------------
function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

let cacheHistoricoLogs = [];

window.carregarHistoricoAdmin = async function(mostrarAvisoToast = false) {
  const tbody = document.getElementById('lista-historico-admin-body');
  if (!tbody) return;

  try {
    const res = await fetch('/api/admin/historico?limite=1000', {
      headers: getAuthHeaders()
    });
    const data = await res.json();
    if (res.ok && data.sucesso) {
      cacheHistoricoLogs = data.historico || [];
      renderizarTabelaHistorico(cacheHistoricoLogs);
      if (mostrarAvisoToast) {
        mostrarToast(`Histórico atualizado! ${cacheHistoricoLogs.length} registro(s) encontrado(s).`);
      }
    } else {
      tbody.innerHTML = `<tr><td colspan="7" class="text-center py-4 text-danger">${escapeHtml(data.erro || 'Erro ao carregar histórico.')}</td></tr>`;
    }
  } catch (e) {
    console.error('Erro ao carregar histórico:', e);
    tbody.innerHTML = `<tr><td colspan="7" class="text-center py-4 text-danger">Erro de conexão ao carregar histórico.</td></tr>`;
  }
};

window.filtrarHistoricoAdmin = function() {
  const moduloFiltro = document.getElementById('filtro-historico-modulo')?.value || 'Todos';
  const termoBusca = (document.getElementById('busca-historico-texto')?.value || '').toLowerCase().trim();

  let filtrados = cacheHistoricoLogs;
  if (moduloFiltro !== 'Todos') {
    filtrados = filtrados.filter(item => item.modulo === moduloFiltro);
  }

  if (termoBusca) {
    filtrados = filtrados.filter(item => {
      return (item.item_modificado || '').toLowerCase().includes(termoBusca) ||
             (item.valor_antes || '').toLowerCase().includes(termoBusca) ||
             (item.valor_depois || '').toLowerCase().includes(termoBusca) ||
             (item.usuario || '').toLowerCase().includes(termoBusca) ||
             (item.acao || '').toLowerCase().includes(termoBusca) ||
             (item.data_hora || '').toLowerCase().includes(termoBusca) ||
             (item.modulo || '').toLowerCase().includes(termoBusca);
    });
  }

  renderizarTabelaHistorico(filtrados);
};

function renderizarTabelaHistorico(lista) {
  const tbody = document.getElementById('lista-historico-admin-body');
  if (!tbody) return;

  if (!lista || lista.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="7" class="text-center py-4 text-muted">
          <em>Nenhum registro de alteração encontrado para os filtros selecionados.</em>
        </td>
      </tr>
    `;
    return;
  }

  tbody.innerHTML = lista.map(log => {
    let badgeModuloClass = 'badge-mod-default';
    if (log.modulo === 'Materiais') badgeModuloClass = 'badge-mod-materiais';
    else if (log.modulo === 'Fornecedores') badgeModuloClass = 'badge-mod-fornecedores';
    else if (log.modulo === 'Escala de Preços') badgeModuloClass = 'badge-mod-maquina';
    else if (log.modulo === 'Limites') badgeModuloClass = 'badge-mod-limites';
    else if (log.modulo === 'Parâmetros & Serviços') badgeModuloClass = 'badge-mod-parametros';
    else if (log.modulo === 'ICMS por Estado') badgeModuloClass = 'badge-mod-icms';
    else if (log.modulo === 'Vendedores') badgeModuloClass = 'badge-mod-vendedores';
    else if (log.modulo === 'Segurança') badgeModuloClass = 'badge-mod-seguranca';

    let badgeAcaoClass = 'badge-acao-edit';
    if (log.acao === 'Criação') badgeAcaoClass = 'badge-acao-create';
    else if (log.acao === 'Exclusão') badgeAcaoClass = 'badge-acao-delete';

    return `
      <tr>
        <td class="font-mono text-xs whitespace-nowrap">${escapeHtml(log.data_hora)}</td>
        <td><span class="badge-modulo ${badgeModuloClass}">${escapeHtml(log.modulo)}</span></td>
        <td><span class="badge-acao ${badgeAcaoClass}">${escapeHtml(log.acao)}</span></td>
        <td class="font-medium">${escapeHtml(log.item_modificado)}</td>
        <td><span class="badge-antes" title="Valor Anterior">${escapeHtml(log.valor_antes || '-')}</span></td>
        <td><span class="badge-depois" title="Novo Valor">${escapeHtml(log.valor_depois || '-')}</span></td>
        <td class="text-xs text-muted">${escapeHtml(log.usuario || 'Admin')}</td>
      </tr>
    `;
  }).join('');
}


