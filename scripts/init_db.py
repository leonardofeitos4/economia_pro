
#!/usr/bin/env python3
"""
Script de Inicialização do Banco de Dados
Cria as tabelas e popula com dados iniciais
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime, timedelta
import hashlib
import random

# Adiciona o diretório raiz ao path
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

# Import dos modelos
from app.database import Base, engine
from models.usuario import Usuario, TipoUsuario
from models.indicador import Indicador
from models.analise import Analise
from models.assinatura import Assinatura, TipoPlano
from models.pagamento import Pagamento, StatusPagamento

# Configuração do banco
DATABASE_URL = os.getenv("DATABASE_URL")

async def criar_tabelas():
    """Cria todas as tabelas no banco de dados"""
    async with engine.begin() as conn:
        # Drop todas as tabelas (CUIDADO em produção!)
        # await conn.run_sync(Base.metadata.drop_all)
        
        # Cria todas as tabelas
        await conn.run_sync(Base.metadata.create_all)
        print("✅ Tabelas criadas com sucesso!")

def hash_password(password: str) -> str:
    """Gera hash SHA256 da senha"""
    return hashlib.sha256(password.encode()).hexdigest()

async def criar_usuarios(session: AsyncSession):
    """Cria usuários iniciais do sistema"""
    
    usuarios = [
        {
            "email": "admin@economiadatapro.com",
            "senha": hash_password("admin123"),
            "nome": "Administrador",
            "tipo": TipoUsuario.ADMIN,
            "ativo": True,
            "bio": "Administrador do sistema EconomiaData Pro"
        },
        {
            "email": "joao.silva@economiadatapro.com",
            "senha": hash_password("jornalista123"),
            "nome": "João Silva",
            "tipo": TipoUsuario.JORNALISTA,
            "ativo": True,
            "bio": "Economista especializado em mercado financeiro com 10 anos de experiência"
        },
        {
            "email": "maria.santos@economiadatapro.com",
            "senha": hash_password("jornalista123"),
            "nome": "Maria Santos",
            "tipo": TipoUsuario.JORNALISTA,
            "ativo": True,
            "bio": "Analista de macroeconomia e políticas monetárias"
        },
        {
            "email": "pedro.costa@economiadatapro.com",
            "senha": hash_password("jornalista123"),
            "nome": "Pedro Costa",
            "tipo": TipoUsuario.JORNALISTA,
            "ativo": True,
            "bio": "Especialista em análise de indicadores e tendências econômicas"
        },
        {
            "email": "assinante@teste.com",
            "senha": hash_password("assinante123"),
            "nome": "Assinante Teste",
            "tipo": TipoUsuario.ASSINANTE,
            "ativo": True,
            "bio": None
        }
    ]
    
    for user_data in usuarios:
        # Verifica se usuário já existe
        result = await session.execute(
            text("SELECT id FROM usuarios WHERE email = :email"),
            {"email": user_data["email"]}
        )
        if not result.scalar():
            user = Usuario(**user_data)
            session.add(user)
    
    await session.commit()
    print("✅ Usuários criados com sucesso!")

async def criar_indicadores(session: AsyncSession):
    """Cria indicadores econômicos iniciais"""
    
    indicadores = [
        # Indicadores Monetários
        {
            "nome": "Taxa Selic",
            "slug": "taxa-selic",
            "categoria": "Monetário",
            "valor_atual": "11,25%",
            "variacao": 4.65,
            "descricao": "Taxa básica de juros da economia brasileira",
            "fonte": "Banco Central do Brasil",
            "serie_bcb": 432,
            "icone": "percent",
            "cor": "#2563EB",
            "ordem": 1
        },
        {
            "nome": "CDI",
            "slug": "cdi",
            "categoria": "Monetário",
            "valor_atual": "11,15%",
            "variacao": 4.60,
            "descricao": "Certificado de Depósito Interbancário",
            "fonte": "B3",
            "serie_bcb": 4389,
            "icone": "bank",
            "cor": "#6366F1",
            "ordem": 2
        },
        
        # Indicadores de Inflação
        {
            "nome": "IPCA",
            "slug": "ipca",
            "categoria": "Inflação",
            "valor_atual": "4,87%",
            "variacao": 5.41,
            "descricao": "Índice Nacional de Preços ao Consumidor Amplo",
            "fonte": "IBGE",
            "serie_bcb": 433,
            "icone": "flame",
            "cor": "#EF4444",
            "ordem": 3
        },
        {
            "nome": "IGP-M",
            "slug": "igp-m",
            "categoria": "Inflação",
            "valor_atual": "3,25%",
            "variacao": 2.20,
            "descricao": "Índice Geral de Preços - Mercado",
            "fonte": "FGV",
            "serie_bcb": 189,
            "icone": "trending-up",
            "cor": "#F59E0B",
            "ordem": 4
        },
        
        # Câmbio
        {
            "nome": "Dólar (USD/BRL)",
            "slug": "dolar-usdbrl",
            "categoria": "Câmbio",
            "valor_atual": "R$ 5,47",
            "variacao": -7.60,
            "descricao": "Cotação do dólar americano",
            "fonte": "Banco Central do Brasil",
            "serie_bcb": 1,
            "icone": "currency-dollar",
            "cor": "#10B981",
            "ordem": 5
        },
        {
            "nome": "Euro (EUR/BRL)",
            "slug": "euro-eurbrl",
            "categoria": "Câmbio",
            "valor_atual": "R$ 5,95",
            "variacao": -6.80,
            "descricao": "Cotação do euro",
            "fonte": "Banco Central do Brasil",
            "serie_bcb": 21619,
            "icone": "currency-eur",
            "cor": "#0EA5E9",
            "ordem": 6
        },
        
        # Atividade Econômica
        {
            "nome": "PIB",
            "slug": "pib",
            "categoria": "Atividade",
            "valor_atual": "R$ 2,9 tri",
            "variacao": 2.90,
            "descricao": "Produto Interno Bruto trimestral",
            "fonte": "IBGE",
            "icone": "chart-line",
            "cor": "#8B5CF6",
            "ordem": 7
        },
        {
            "nome": "Produção Industrial",
            "slug": "producao-industrial",
            "categoria": "Atividade",
            "valor_atual": "102,40",
            "variacao": 1.59,
            "descricao": "Índice de produção industrial",
            "fonte": "IBGE",
            "serie_bcb": 21859,
            "icone": "factory",
            "cor": "#6B7280",
            "ordem": 8
        },
        {
            "nome": "Vendas no Varejo",
            "slug": "vendas-varejo",
            "categoria": "Atividade",
            "valor_atual": "4,80%",
            "variacao": 14.29,
            "descricao": "Vendas do comércio varejista",
            "fonte": "IBGE",
            "serie_bcb": 1455,
            "icone": "shopping-cart",
            "cor": "#EC4899",
            "ordem": 9
        },
        
        # Emprego
        {
            "nome": "Taxa de Desemprego",
            "slug": "taxa-desemprego",
            "categoria": "Emprego",
            "valor_atual": "7,80%",
            "variacao": -3.70,
            "descricao": "Taxa de desocupação PNAD Contínua",
            "fonte": "IBGE",
            "serie_bcb": 24369,
            "icone": "users",
            "cor": "#14B8A6",
            "ordem": 10
        },
        {
            "nome": "Rendimento Médio",
            "slug": "rendimento-medio",
            "categoria": "Emprego",
            "valor_atual": "R$ 3.247",
            "variacao": 1.82,
            "descricao": "Rendimento médio real dos trabalhadores",
            "fonte": "IBGE",
            "icone": "wallet",
            "cor": "#22C55E",
            "ordem": 11
        },
        
        # Mercado
        {
            "nome": "Ibovespa",
            "slug": "ibovespa",
            "categoria": "Mercado",
            "valor_atual": "127.845 pts",
            "variacao": 5.45,
            "descricao": "Índice da Bolsa de Valores de São Paulo",
            "fonte": "B3",
            "serie_bcb": 7,
            "icone": "chart-bar",
            "cor": "#F97316",
            "ordem": 12
        },
        {
            "nome": "Balança Comercial",
            "slug": "balanca-comercial",
            "categoria": "Mercado",
            "valor_atual": "US$ 98,5 bi",
            "variacao": 6.74,
            "descricao": "Saldo da balança comercial brasileira",
            "fonte": "MDIC",
            "serie_bcb": 24621,
            "icone": "scales",
            "cor": "#06B6D4",
            "ordem": 13
        },
        
        # Crédito
        {
            "nome": "Volume de Crédito",
            "slug": "volume-credito",
            "categoria": "Crédito",
            "valor_atual": "R$ 5.847 bi",
            "variacao": 2.72,
            "descricao": "Volume total de crédito do sistema financeiro",
            "fonte": "Banco Central do Brasil",
            "serie_bcb": 20539,
            "icone": "credit-card",
            "cor": "#7C3AED",
            "ordem": 14
        },
        {
            "nome": "Taxa de Inadimplência",
            "slug": "taxa-inadimplencia",
            "categoria": "Crédito",
            "valor_atual": "3,10%",
            "variacao": -6.06,
            "descricao": "Taxa de inadimplência do sistema financeiro",
            "fonte": "Banco Central do Brasil",
            "serie_bcb": 21082,
            "icone": "warning",
            "cor": "#DC2626",
            "ordem": 15
        }
    ]
    
    for ind_data in indicadores:
        # Verifica se indicador já existe
        result = await session.execute(
            text("SELECT id FROM indicadores WHERE slug = :slug"),
            {"slug": ind_data["slug"]}
        )
        if not result.scalar():
            indicador = Indicador(**ind_data)
            session.add(indicador)
    
    await session.commit()
    print("✅ Indicadores criados com sucesso!")

async def criar_analises_exemplo(session: AsyncSession):
    """Cria algumas análises de exemplo"""
    
    # Busca IDs dos jornalistas e indicadores
    jornalistas_result = await session.execute(
        text("SELECT id, nome FROM usuarios WHERE tipo = 'JORNALISTA'")
    )
    jornalistas = jornalistas_result.fetchall()
    
    indicadores_result = await session.execute(
        text("SELECT id, nome, slug FROM indicadores LIMIT 5")
    )
    indicadores = indicadores_result.fetchall()
    
    if jornalistas and indicadores:
        analises = [
            {
                "indicador_id": indicadores[0][0],
                "autor_id": jornalistas[0][0],
                "titulo": "Copom mantém Selic em 11,25% com viés de alta",
                "resumo": "O Comitê de Política Monetária decidiu manter a taxa básica de juros, mas sinalizou possível alta na próxima reunião devido às pressões inflacionárias.",
                "conteudo": """
                <p>Em decisão unânime, o Copom manteve a taxa Selic em 11,25% ao ano, conforme esperado pelo mercado. 
                No entanto, o comunicado trouxe um tom mais hawkish, indicando preocupação com a persistência da inflação.</p>
                
                <h3>Principais pontos da decisão:</h3>
                <ul>
                    <li>Inflação de serviços permanece resiliente</li>
                    <li>Expectativas de inflação desancoradas</li>
                    <li>Cenário externo ainda desafiador</li>
                </ul>
                
                <p>A projeção do BC para o IPCA de 2024 subiu de 3,8% para 4,1%, refletindo a deterioração do cenário inflacionário.
                Para 2025, a projeção está em 3,5%, ainda acima do centro da meta.</p>
                
                <h3>Impactos esperados:</h3>
                <p>Com a sinalização do BC, o mercado já precifica 70% de chance de alta de 0,5 p.p. na próxima reunião.
                Isso deve pressionar os juros futuros e impactar negativamente os ativos de risco.</p>
                """,
                "destaque": True,
                "premium": True,
                "visualizacoes": random.randint(100, 1000)
            },
            {
                "indicador_id": indicadores[1][0],
                "autor_id": jornalistas[1][0],
                "titulo": "IPCA fecha 2024 acima da meta, pressionado por alimentos",
                "resumo": "A inflação oficial fechou o ano em 4,87%, acima do teto da meta de 4,5%, com forte pressão dos alimentos.",
                "conteudo": """
                <p>O IPCA de dezembro veio em 0,52%, levando o acumulado de 2024 para 4,87%, acima do teto da meta estabelecida pelo CMN.</p>
                
                <h3>Principais vilões da inflação:</h3>
                <ul>
                    <li>Alimentação no domicílio: +8,23%</li>
                    <li>Carnes: +20,84%</li>
                    <li>Energia elétrica: +5,12%</li>
                </ul>
                
                <p>A pressão dos alimentos foi intensificada pelo clima adverso e pelo câmbio depreciado no início do ano.</p>
                """,
                "destaque": True,
                "premium": False,
                "visualizacoes": random.randint(100, 1000)
            },
            {
                "indicador_id": indicadores[2][0],
                "autor_id": jornalistas[0][0],
                "titulo": "Dólar recua após intervenção do BC e melhora externa",
                "resumo": "Moeda americana cai 2% após BC vender US$ 4 bilhões em leilões à vista.",
                "conteudo": """
                <p>O dólar comercial fechou em queda de 2,15%, cotado a R$ 5,47, após forte intervenção do Banco Central.</p>
                
                <h3>Fatores da queda:</h3>
                <ul>
                    <li>BC vendeu US$ 4 bi em leilões à vista</li>
                    <li>Fed sinalizou pausa no ciclo de alta</li>
                    <li>Commodities em alta beneficiam real</li>
                </ul>
                """,
                "destaque": False,
                "premium": True,
                "visualizacoes": random.randint(100, 1000)
            }
        ]
        
        for analise_data in analises:
            analise = Analise(**analise_data)
            session.add(analise)
        
        await session.commit()
        print("✅ Análises de exemplo criadas com sucesso!")

async def criar_assinatura_teste(session: AsyncSession):
    """Cria uma assinatura de teste para o usuário assinante"""
    
    # Busca o usuário assinante
    result = await session.execute(
        text("SELECT id FROM usuarios WHERE email = 'assinante@teste.com'")
    )
    user_id = result.scalar()
    
    if user_id:
        # Cria assinatura ativa
        assinatura = Assinatura(
            usuario_id=user_id,
            plano=TipoPlano.MENSAL,
            ativa=True,
            data_inicio=datetime.utcnow(),
            data_fim=datetime.utcnow() + timedelta(days=30),
            valor=29.90
        )
        session.add(assinatura)
        
        # Cria pagamento aprovado
        pagamento = Pagamento(
            usuario_id=user_id,
            assinatura_id=1,  # Será ajustado após commit
            valor=29.90,
            valor_final=29.90,
            status=StatusPagamento.APROVADO,
            metodo="cartao",
            data_confirmacao=datetime.utcnow()
        )
        session.add(pagamento)
        
        await session.commit()
        print("✅ Assinatura de teste criada com sucesso!")

async def main():
    """Função principal de inicialização"""
    print("=" * 50)
    print("🚀 INICIALIZANDO BANCO DE DADOS")
    print("=" * 50)
    
    try:
        # Cria as tabelas
        await criar_tabelas()
        
        # Cria sessão
        async_session = sessionmaker(
            engine, class_=AsyncSession, expire_on_commit=False
        )
        
        async with async_session() as session:
            # Popula dados iniciais
            await criar_usuarios(session)
            await criar_indicadores(session)
            await criar_analises_exemplo(session)
            await criar_assinatura_teste(session)
        
        print("\n" + "=" * 50)
        print("✅ BANCO DE DADOS INICIALIZADO COM SUCESSO!")
        print("=" * 50)
        
        print("\n📝 CREDENCIAIS DE ACESSO:")
        print("-" * 30)
        print("ADMIN:")
        print("  Email: admin@economiadatapro.com")
        print("  Senha: admin123")
        print("\nJORNALISTAS:")
        print("  Email: joao.silva@economiadatapro.com")
        print("  Senha: jornalista123")
        print("\n  Email: maria.santos@economiadatapro.com")
        print("  Senha: jornalista123")
        print("\nASSINANTE TESTE:")
        print("  Email: assinante@teste.com")
        print("  Senha: assinante123")
        print("-" * 30)
        print("\n⚠️  IMPORTANTE: Altere essas senhas em produção!")
        
    except Exception as e:
        print(f"\n❌ ERRO ao inicializar banco: {e}")
        raise
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())