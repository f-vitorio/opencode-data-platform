# Instagram Growth Skill

Sistema automatizado de criação e posting de vídeos para o perfil do Instagram/FVS7 no Buffer.

## Objetivo
Automatizar a criação de vídeos verticais (9:16) para o Instagram Reels e o posting no Buffer, similar ao workflow do YouTube Shorts com a skill youtube-growth.

## Fluxo de Trabalho

### 1. Criação de Vídeos
- Executar: `video-creator` com tema definido pelo usuário
- Vídeos salvos em pasta designada: `~/.config/opencode/skills/instagram-growth/videos/`
- Formato: MP4, vertical 9:16, com narração ElevenLabs e legendas

### 2. Integração Buffer
- API do Buffer ou pasta assistida monitorando `~/.config/opencode/skills/instagram-growth/videos/`
- Posting automático quando novo vídeo é adicionado à pasta
- Configurações padrão: horário, legenda, hashtags

### 3. Workflow Completo

```
Usuário → Define tema/quantidade → System → video-creator → Vídeos salvos → Buffer API → Posta automático → Analytics → Dados para próxima iteração
```

## Comandos Principais

### Criar novo vídeo
```
skill video-creator
```
- Solicita tema, narração, estilo
- Gera vídeo vertical 9:16
- Salva em pasta definida

### Postar no Buffer
```
# Via API Buffer ou monitoramento de pasta
# O usuário configura a integração conforme sua conta Buffer
```

### Listar vídeos prontos
```
ls ~/.config/opencode/skills/instagram-growth/videos/
```

### Próximos passos para o usuário
1. Configurar integração Buffer (API key ou pasta monitorada)
2. Definir primeira quantidade de vídeos e temas
3. Executar criação dos vídeos
4. Verificar posting automático no Buffer

## Configuração Inicial

1. **Integração Buffer**: 
   - API Key ou token de acesso
   - Conta conectada
   - Pasta de upload (opcional: `~/.config/opencode/skills/instagram-growth/videos/`)

2. **Pasta de vídeos**:
   - `~/.config/opencode/skills/instagram-growth/videos/`
   - Criada automaticamente pelo sistema

3. **Frequência padrão**:
   - 1 vídeo por dia (configurável no Buffer)
   - Legendas automáticas baseadas no tema