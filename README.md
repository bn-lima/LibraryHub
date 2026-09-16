# LibraryHub

API para gerenciamento de uma biblioteca. O sistema organiza contas, catálogo de livros, empréstimos, reservas e operações de funcionários. A API foi construída com Django REST Framework, autenticação JWT e PostgreSQL.

## Resumo rápido

- Contas podem ser criadas por convite enviado por e-mail.
- Usuários autenticados montam um empréstimo com até três exemplares e podem transformá-lo em uma reserva.
- Funcionários administram contas, livros, empréstimos e reservas.
- Capas de livros e fotos de perfil são armazenadas em `media/`.
- Os e-mails são impressos no console durante o desenvolvimento.

## Stack e estrutura

- Python, Django 6.0.7 e Django REST Framework 3.17.1
- SimpleJWT para access tokens e refresh tokens
- `django-filter` para filtros de listagem
- PostgreSQL 16 em Docker
- Pillow para imagens
- Apps: `accounts`, `library`, `loan` e `control_panel`

Os modelos principais são:

- `Account`: usuário do sistema, autenticado pelo e-mail. Pode ter o papel `Client` ou `Employee`.
- `PendingRegistration`, `RegisterToken` e `ResetPasswordToken`: fluxo de ativação e recuperação de senha.
- `Book`: nome, capa, categoria, sinopse, autor, quantidade, status e timestamps.
- `Loan` e `LoanItem`: empréstimo em montagem ou associado a uma conta.
- `LoanReservation` e `ReservedItem`: reserva criada a partir dos itens de um empréstimo.

## Executando localmente

### Com Docker Compose

O Compose sobe um PostgreSQL e a API na porta `8000`. O serviço `api` executa as migrações e inicia o servidor automaticamente.

```bash
docker compose up --build
```

API: `http://localhost:8000`

### Sem Docker

É necessário ter PostgreSQL disponível e um ambiente Python configurado.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

O projeto lê as configurações do arquivo `.env` por meio de `python-dotenv`. As variáveis esperadas são:

```env
POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=
POSTGRES_HOST=
POSTGRES_PORT=
SECRET_KEY=
DEBUG=
```

O arquivo `.env` não deve ser versionado nem exposto. Em produção, `DEBUG` deve ser desativado, a `SECRET_KEY` deve ser mantida em segredo e o servidor de desenvolvimento deve ser substituído por um servidor WSGI/ASGI adequado.

## Autenticação

Os endpoints protegidos usam o cabeçalho:

```http
Authorization: Bearer <access_token>
```

O access token dura 15 minutos e o refresh token dura 7 dias. O logout coloca os refresh tokens emitidos para a conta na blacklist. Trocar a senha também invalida os refresh tokens da conta.

`IsAdminUser` verifica `is_staff` do Django. O papel `Employee` é uma regra adicional usada pelo painel, portanto ter `role=Employee` não torna automaticamente a conta um administrador Django.

## Endpoints de contas

Prefixo: `/account/`

### Registro e sessão

| Método e endpoint | Acesso | O que recebe | O que devolve |
|---|---|---|---|
| `POST /account/request/registration/` | Público | `email` | `200` e `{"message": "A confirmation email was sent to you"}`. Cria uma solicitação pendente e envia um token por e-mail. |
| `POST /account/activate/{register_token}/` | Público | `username`, `password`, `confirm_password` e `profile` opcional | `200` e `{"message": "Account activated successfully"}`. Cria a conta usando o e-mail da solicitação pendente. |
| `POST /account/login/` | Público | `email`, `password` | `200` com `access_token` e `refresh_token`. |
| `POST /account/logout/` | Autenticado | Corpo vazio | `200` e `{"message": "Logout successful"}`. Invalida os refresh tokens da conta. |
| `POST /account/refresh/` | Público | `refresh_token` | `200` com `new_access_token`. |

O token de registro expira em 15 minutos e a solicitação pendente expira em 7 dias. São permitidos no máximo três tokens de registro ativos para a mesma solicitação.

### Recuperação de senha

| Método e endpoint | Acesso | O que recebe | O que devolve |
|---|---|---|---|
| `POST /account/password/request/` | Autenticado | Corpo vazio | Pretende devolver `200` com `message` e o conteúdo do e-mail enviado. |
| `POST /account/password/forgot/` | Público | `email` | Pretende devolver `200` com `message` e o conteúdo do e-mail enviado. |
| `POST /account/password/reset/{reset_token}/` | Autenticado | `new_password`, `confirm_new_password` | `200` e `{"message": "Password updated successfully"}`. |

Senhas precisam passar pelos validadores do projeto e ter pelo menos oito caracteres, sem espaços. O reset exige confirmação, não permite repetir a senha atual e desativa os tokens de reset anteriores.

### Erros comuns da conta

Respostas de validação normalmente usam `400` com uma mensagem ou um objeto de erros do serializer. Credenciais inválidas, token expirado/inválido, e-mail já cadastrado, username repetido e excesso de solicitações são rejeitados dessa forma. Endpoints protegidos sem um JWT válido retornam `401`.

## Catálogo público

Prefixo: `/library/`

| Método e endpoint | Acesso | O que recebe | O que devolve |
|---|---|---|---|
| `GET /library/books/` | Público | Query params opcionais `name`, `category`, `author`, `page` e `page_size` | `200` paginado. Cada item contém `book_cover`, `book_id`, `name`, `category` e `quantity`. |
| `GET /library/book/{id}/detail/` | Público | `id` inteiro no path | `200` com o livro, incluindo `id`, `name`, `book_cover`, `category`, `synopsis`, `quantity`, `author` e `active`. |

A listagem pública mostra somente livros com `active=true`. Os filtros de nome, categoria e autor usam busca parcial sem diferenciar maiúsculas e minúsculas. A página padrão tem 15 itens e aceita no máximo 100 por página.

Listagens paginadas seguem o formato padrão do DRF, com `count`, `next`, `previous` e `results`. Um livro inexistente retorna `404`.

## Empréstimo do usuário

Prefixo: `/loan/`. Todos estes endpoints exigem autenticação.

| Método e endpoint | O que recebe | O que devolve |
|---|---|---|
| `GET /loan/detail/` | Nada | `200` com `{"loan": ...}`. O empréstimo contém `created_at` e `items`; cada item contém `id`, `book`, `quantity` e `book_name`. |
| `POST /loan/book/{id}/add/` | `quantity` opcional, padrão `1` | `200` e `{"message": "Book quantity updated in the loan"}`. |
| `POST /loan/book/{id}/remove/` | `quantity` opcional, padrão `1` | `200` e mensagem de atualização. Remove o item quando a quantidade chega a zero. |
| `POST /loan/reserve/` | Corpo vazio | `201` e `{"message": "Reservation was successfully"}`. Cria a reserva, baixa o estoque e desativa o empréstimo. |
| `POST /loan/cancel/` | Corpo vazio | `200` e `{"message": "Reservation cancelled successfully"}`. Cancela a reserva ativa do usuário e devolve os itens ao estoque. |
| `GET /loan/reservations/` | `page` e `page_size` opcionais | `200` paginado. Cada item contém `reservation_id`, `created_at` e `due_date`. |
| `GET /loan/reservation/{id}/detail/` | `id` inteiro no path | `200` com status da reserva e `reserved_items`, incluindo livro e quantidade. |

O empréstimo é criado automaticamente quando necessário. A quantidade deve ser positiva, o livro precisa estar ativo e o total do empréstimo não pode passar de três exemplares. Também é preciso haver estoque suficiente. Uma conta só pode ter uma reserva não devolvida e não cancelada. A retirada define prazo padrão de sete dias.

A listagem de reservas filtra pela conta autenticada. O detalhe, porém, usa o ID recebido sem restringir o queryset à conta autenticada; clientes que conheçam outro ID podem consultar essa reserva. Isso é uma limitação atual da implementação.

## Painel de controle

Prefixo: `/control-panel/`. As operações do painel exigem JWT. As operações marcadas como `Employee` também exigem `request.user.role == "Employee"`; as operações marcadas como administrador usam `is_staff`.

### Contas e registros pendentes

| Método e endpoint | Acesso | O que recebe | O que devolve |
|---|---|---|---|
| `GET /control-panel/account/list/` | `is_staff` | `role`, `page`, `page_size` | `200` paginado; itens com `email`, `role` e `account_id`. |
| `GET /control-panel/account/{id}/detail/` | `is_staff` | `id` no path | `200` com `profile`, `email`, `username`, `role` e `account_id`. |
| `PATCH /control-panel/account/{id}/update/` | `is_staff` | `confirmation_password` obrigatório; `username`, `email`, `role`, `password` e `profile` opcionais | `200` e `{"message": "Account updated successfully"}`. |
| `GET /control-panel/request-registration/list/` | `is_staff` | `email`, `created_at`, `expired`, `expires_at`, `active`, `page`, `page_size` | `200` paginado com todos os campos de `PendingRegistration` e `registration_id`. |
| `GET /control-panel/request-registration/{id}/detail/` | `is_staff` | `id` no path | `200` com os dados completos da solicitação pendente. |

A atualização de conta exige a senha do administrador autenticado. Se a senha da conta editada mudar, seus refresh tokens são invalidados.

### Livros

| Método e endpoint | Acesso | O que recebe | O que devolve |
|---|---|---|---|
| `GET /control-panel/book/list/` | `Employee` | `name`, `category`, `synopsis`, `quantity`, `author`, `active`, `created_at`, `updated_at`, `page`, `page_size` | `200` paginado; itens com `book_cover`, `book_id`, `name`, `category`, `quantity` e `active`. |
| `POST /control-panel/book/register/` | `Employee` | Campos do livro: `name`, `book_cover` opcional, `category`, `synopsis`, `quantity`, `author` e `active` opcional | `201` e `{"message": "Book registered successfully"}`. |
| `GET /control-panel/book/{id}/detail/` | `Employee` | `id` no path | `200` com todos os campos do livro e `book_id`. |
| `PUT/PATCH /control-panel/book/{id}/update/` | `Employee` | Campos atualizáveis do livro | `200` com o objeto atualizado. |

As categorias aceitas incluem `fiction`, `fantasy`, `science_fiction`, `romance`, `horror`, `mystery`, `thriller`, `adventure`, `drama`, `comedy`, `biography`, `history`, `science`, `technology`, `education`, `business`, `finance`, `politics`, `religion`, `poetry`, `classics`, `children`, `young_adult`, `cooking`, `travel`, `art` e `health`.

### Empréstimos no painel

| Método e endpoint | Acesso | O que recebe | O que devolve |
|---|---|---|---|
| `GET /control-panel/loan/list/` | `Employee` | `account_email`, `active`, `created_at`, `page`, `page_size` | `200` paginado com dados do empréstimo, `account_email` e `total_items`. |
| `GET /control-panel/loan/{id}/detail/` | `Employee` | `id` no path | `200` com `loan_id`, `active`, `created_at`, proprietário, `total_items` e `items`. |
| `POST /control-panel/loan/{id}/toggle-status/` | `Employee` | `active` booleano | `200` e `{"message": "Loan status updated successfully"}`. |
| `POST /control-panel/loan/account/{account_id}/create/` | `Employee` | Corpo vazio | `200` com mensagem e o objeto `loan`; cria ou retorna o empréstimo ativo da conta. |
| `GET /control-panel/loan/account/{account_id}/list/` | `Employee` | `page`, `page_size` | `200` paginado com os empréstimos da conta. |
| `POST /control-panel/loan/{loan_id}/book/{book_id}/add/` | `Employee` | `quantity` opcional, padrão `1` | `201` e `{"message": "Book added to loan successfully"}`. |
| `POST /control-panel/loan/{loan_id}/book/{book_id}/remove/` | `Employee` | `quantity` opcional, padrão `1` | `200` com mensagem informando se o item foi removido ou apenas reduzido. |

Um empréstimo não pode ser reativado se a conta já tiver outro empréstimo ativo. Quantidades inválidas, livros inativos ou estoque insuficiente geram erro de validação.

### Reservas no painel

| Método e endpoint | Acesso | O que recebe | O que devolve |
|---|---|---|---|
| `GET /control-panel/loan/loan-reservation/list/` | `Employee` | `loan`, `account_email`, `account_username`, `created_at`, `due_date`, `returned`, `returned_at`, `overdue`, `canceled`, `picked_up`, `page`, `page_size` | `200` paginado com os campos da reserva. |
| `GET /control-panel/loan/loan-reservation/{id}/detail/` | `Employee` | `id` no path | Pretende devolver `200` com a reserva, o empréstimo, a conta, status e itens reservados. A implementação atual tem um erro na chamada do método pai e pode falhar com `TypeError`. |
| `POST /control-panel/loan/account/{account_id}/account-loan/{loan_id}/reservation/` | `Employee` | Corpo vazio | `200` com mensagem e `loan_reservation`. A conta precisa ser dona do empréstimo ativo e não ter outra reserva ativa. |
| `POST /control-panel/loan/loan-reservation/{id}/pickup/` | `Employee` | Corpo vazio | `200` e `{"message": "The reservation was picked up successfully"}`; define o prazo de sete dias. |
| `POST /control-panel/loan/loan-reservation/{id}/return/` | `Employee` | Corpo vazio | `200` e `{"message": "Loan reservation was returned successfully"}`; devolve os itens ao estoque. |
| `POST /control-panel/loan/loan-reservation/{id}/extend/` | `is_staff` | `new_due_date` e `confirmation_password` | `200` e `{"message": "Due date updated successfully"}`. O novo prazo deve estar entre agora e 30 dias. |
| `POST /control-panel/loan/loan-reservation/{id}/cancel/` | `is_staff` | `confirmation_password` | `200` e `{"message": "loan_reservation canceled successfully"}`; devolve os itens ao estoque. |

Uma reserva não pode ser retirada se já foi retirada, devolvida ou cancelada. Devolução exige retirada prévia. Reservas vencidas são marcadas como `overdue` e não podem ser estendidas ou canceladas pelo fluxo administrativo.

## Paginação e erros

Os parâmetros de paginação são `page` e `page_size`. O limite padrão/máximo é definido por recurso: livros públicos e do painel usam 15/100, contas 10/100, empréstimos 20/100, reservas do usuário 10/100 e reservas do painel 15/150.

Os códigos usados com mais frequência são:

- `200`: consulta, atualização ou operação concluída.
- `201`: criação de reserva do usuário ou cadastro de livro.
- `400`: dados inválidos ou regra de negócio não atendida.
- `401`: autenticação ausente, inválida ou expirada.
- `403`: usuário autenticado sem permissão.
- `404`: recurso não encontrado.

## Comandos de manutenção

Os comandos podem ser executados com `python manage.py <comando>`:

```bash
python manage.py deactivate_expired_reset_tokens
python manage.py expire_register_tokens
python manage.py mark_pending_registrations_as_expired
python manage.py mark_loans_as_overdue
```

Eles desativam tokens expirados, expiram solicitações pendentes e marcam reservas vencidas. Em um ambiente real, devem ser agendados por cron, worker ou outro mecanismo de tarefas.

## Rotas adicionais

- `/admin/`: interface administrativa padrão do Django.
- `/media/`: arquivos enviados, quando servidos pela configuração de desenvolvimento.