from datetime import datetime, timedelta

###############################################################################
##################Usando na dash procon########################################
###############################################################################
def query_datas():
    return """
SELECT 
    MIN(createdAt) AS menor_data, 
    MAX(createdAt) AS maior_data 
FROM 
    process
WHERE 
    DATE(createdAt) >= CURDATE() - INTERVAL 30 DAY; 
"""


def query_datas_2():
    return """
SELECT 
    MIN(createdAt) AS menor_data, 
    MAX(createdAt) AS maior_data 
FROM 
    process

"""


def query_conta_processo_aberto(id, data_inicial, data_final, tabela):
    return f"""
    select
	count(*) as "Numero de Processos"
from
	(
	select
		i.process_id
	from
		procon_uberlandia.interaction i
    inner join {tabela} x
    on i.process_id = x.process_id
	where
		i.type_interaction_id in {id}
		and 
		i.createdAt BETWEEN '{data_inicial} 00:00:00' and '{data_final} 23:59:59'
	group by
		i.process_id
) as x; 
"""


def query_conta_auto_constatacao(data_inicial, data_final, id):
    return f"""
    SELECT COUNT(*) FROM interaction i WHERE i.type_interaction_id in {id} and i.createdAt BETWEEN '{data_inicial} 00:00:00' and '{data_final} 23:59:59'"""


def query_conta_processo_especifico(id, tabela):
    return f"""
    select tp.name AS "Tipo de Processo", COUNT(p.id) AS "Numero de Processos" from process p 
inner join type_process tp 
on p.type_process_id = tp.id
inner join {tabela} x
on p.id = x.process_id

where type_process_id = {id} and p.active = 1
group by tp.id; 
"""

def querry_origem_processo(data_inicial, data_final):
    return f"""
SELECT origin.name AS Origem, COUNT(process.id) AS "Numero de Processos"
FROM origin
JOIN process ON origin.id = process.origin_id
WHERE process.type_process_id IN (2,3) AND process.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59' 
GROUP BY origin.name
ORDER BY COUNT(process.id) DESC
"""

def acordos_celebrados_por_tipo_de_processo(data_inicial, data_final):
    return f"""
SELECT COUNT(*) AS "Processos", tp.name AS "Tipo de Processo", o.name AS "Origem"
FROM (
SELECT COUNT(i.process_id), p.type_process_id, p.origin_id
FROM process p
INNER JOIN interaction i ON i.process_id = p.id
WHERE p.id IN (
SELECT process_id
FROM interaction
WHERE type_interaction_id IN (249, 257, 251, 111, 252, 201, 202, 276, 343) AND i.createdAt BETWEEN '{data_inicial}' AND '{data_final} 23:59:59')
GROUP BY i.process_id
ORDER BY i.process_id
) AS x
INNER JOIN type_process tp ON tp.id = x.type_process_id 
INNER JOIN origin o ON o.id = x.origin_id
GROUP BY x.type_process_id, x.origin_id
"""

def audiencias_por_status(data_inicial, data_final):
    return f"""
SELECT count(mc.id) as "Audiências", ms.name as "Status" 
FROM meet_calendar mc left join meet_status ms ON ms.id = mc.meet_status_id 
WHERE mc.start_date BETWEEN '{data_inicial}' AND '{data_final}' and mc.meet_status_id IN (4, 2)
GROUP BY mc.meet_status_id
"""
def audiencias_por_ata(data_inicial, data_final):
    return f"""
SELECT COUNT(mr.meet_calendar_id) AS 'Número de Audiências', mr.`name` AS 'Ata de Audiência'
FROM meet_resolution mr
INNER JOIN meet_calendar mc ON mc.id = mr.meet_calendar_id


WHERE mc.meet_status_id = 4 and mc.start_date BETWEEN '{data_inicial}' AND '{data_final}'
GROUP BY mr.`name`
"""

def query_conta_audiencia_remarcada(data_inicial, data_final):
    return f"""
SELECT COUNT(*) AS "Número de Audiências Remarcadas"
from interaction i
where i.type_interaction_id = 277 and i.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
"""

def query_conta_ausencia_fonecedor(data_inicial, data_final):
    return f"""SELECT c.trade_name as "Empresa",COUNT(DISTINCT(i.process_id)) AS "Número de Ausências" FROM interaction i
INNER join procon_main.company c ON c.cnpj = i.`to`
INNER JOIN meet_resolution mr ON mr.process_id = i.process_id
WHERE mr.meet_status_id = 4 AND i.type_interaction_id = 185 AND i.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY c.trade_name
ORDER BY COUNT(DISTINCT(i.process_id)) DEsc"""


def validate_user_session(session):
    return f"""
SELECT sug.login as session, su.login, sug.group_id 
FROM procon_main.sec_users su
LEFT JOIN procon_main.sec_users_groups sug
ON su.login = sug.login
WHERE sug.login = {session}
AND sug.group_id IN (1, 37, 42);
"""

def querry_classifica(data_inicial, data_final):
    return f"""
SELECT cl1.name as "Classificação 1", 
cl2.name as "Classificação 2", 
cl3.name as "Classificação 3", 
cl4.name as "Classificação 4", 
COUNT(p.id) as Total
FROM process p
INNER JOIN process_classification pc ON pc.process_id = p.id
INNER JOIN classification cl1 ON cl1.id = pc.classification_id1
INNER JOIN classification cl2 ON cl2.id = pc.classification_id2
INNER JOIN classification cl3 ON cl3.id = pc.classification_id3
INNER JOIN classification cl4 ON cl4.id = pc.classification_id4
where p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY cl1.name, cl2.name, cl3.name, cl4.name
ORDER BY COUNT(p.id) DESC
"""


def query_classificacao_empresa(data_inicial, data_final):
    return f"""
select
	c1.name as "Classificação 1",
	c2.name as "Classificação 2",
	c3.name as "Classificação 3",
	c4.name as "Classificação 4",
	p.process_number as "Número de Processo",
	tp.name as "Tipo de Processo",
	DATE_FORMAT(p.createdAt, "%d/%m/%Y %H:%i") as "Criado em",
	DATE_FORMAT(p.createdAt, "%m/%Y") as "Mes de Criação",
	c.cnpj as "CNPJ",
	c.trade_name as "Nome Fantasia",
	c.corporate_name as "Razão Social"
from
	procon_uberlandia.process p
inner join procon_uberlandia.process_involved pi
on
	p.id = pi.process_id
inner join procon_main.company c 
on
	pi.involved = c.cnpj
inner join procon_uberlandia.process_classification pc 
on
	p.id = pc.process_id
inner join procon_uberlandia.classification c1
on
	pc.classification_id1 = c1.id
inner join procon_uberlandia.classification c2
on
	pc.classification_id2 = c2.id
inner join procon_uberlandia.classification c3
on
	pc.classification_id3 = c3.id
inner join procon_uberlandia.classification c4
on
	pc.classification_id4 = c4.id
inner join procon_uberlandia.type_process tp 
on p.type_process_id = tp.id 
where
	pi.type_user_id = 1
	and c.corporate_name not like '%teste%'
    and p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
order by c1.name, c2.name, c3.name, c4.name ASC
	"""

def querry_reclamacoes_por_mes():
    return """
SELECT 
    DATE_FORMAT(createdAt, '%Y/%m') AS "Mês/Ano",
    COUNT(*) AS "Número de Processos"
FROM process
WHERE DAYOFWEEK(createdAt) 
GROUP BY DATE_FORMAT(createdAt, '%Y/%m');

"""


def querry_reclamacoes_por_mes_origem():
    return """
SELECT 
    DATE_FORMAT(p.createdAt, '%m/%Y') AS "Data",
    COUNT(p.id) AS "Número de Processos",
    o.name AS Origem
FROM process p
INNER JOIN origin o ON o.id = p.origin_id
GROUP BY Data, Origem
order by p.createdAt DESC;
"""

def querry_reclamacoes_por_hora(data_inicial, data_final):
    return f"""
 SELECT DATE_FORMAT(createdAt, '%H') AS Hora,
    COUNT(*) AS "Número de Reclamações"
    
FROM process p
WHERE p.origin_id =1 and p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:00' 
GROUP BY DATE_FORMAT(createdAt, '%H');

"""


def querry_reclamacoes_por_hora_origem(data_inicial, data_final):
    return f"""
 SELECT DATE_FORMAT(p.createdAt, '%H') AS Hora,
    COUNT(p.id) AS "Número de Processos",
    o.name AS Origem
FROM process p
INNER JOIN origin o ON o.id = p.origin_id
WHERE p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:00'
GROUP BY DATE_FORMAT(p.createdAt, '%H'), origem;
"""
def reclamacao_dia_semana(data_inicial, data_final):
    return f"""
SELECT DAYOFWEEK(createdAt) AS dia_da_semana,
    CASE 
        WHEN DAYOFWEEK(createdAt) = 1 THEN 'Domingo'
        WHEN DAYOFWEEK(createdAt) = 2 THEN 'Segunda-feira'
        WHEN DAYOFWEEK(createdAt) = 3 THEN 'Terça-feira'
        WHEN DAYOFWEEK(createdAt) = 4 THEN 'Quarta-feira'
        WHEN DAYOFWEEK(createdAt) = 5 THEN 'Quinta-feira'
        WHEN DAYOFWEEK(createdAt) = 6 THEN 'Sexta-feira'
        WHEN DAYOFWEEK(createdAt) = 7 THEN 'Sábado'
    END AS nome_dia,
    COUNT(*) AS "Número de Processos"
FROM process
WHERE  process.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY dia_da_semana
ORDER BY DAYOFWEEK(createdAt)

"""


def reclamacao_dia_semana_origem(data_inicial, data_final):
    return f"""
SELECT DAYOFWEEK(p.createdAt) AS dia_da_semana,
    CASE 
        WHEN DAYOFWEEK(p.createdAt) = 1 THEN 'Domingo'
        WHEN DAYOFWEEK(p.createdAt) = 2 THEN 'Segunda-feira'
        WHEN DAYOFWEEK(p.createdAt) = 3 THEN 'Terça-feira'
        WHEN DAYOFWEEK(p.createdAt) = 4 THEN 'Quarta-feira'
        WHEN DAYOFWEEK(p.createdAt) = 5 THEN 'Quinta-feira'
        WHEN DAYOFWEEK(p.createdAt) = 6 THEN 'Sexta-feira'
        WHEN DAYOFWEEK(p.createdAt) = 7 THEN 'Sábado'
    END AS nome_dia,
    COUNT(p.id) AS "Número de Processos",
    o.name AS Origem

FROM process p
INNER JOIN origin o ON o.id = p.origin_id
WHERE  p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:00'
GROUP BY dia_da_semana, origem
ORDER BY DAYOFWEEK(p.createdAt)

"""
def query_processo_empresas_tipo(data_inicial, data_final):
    return f"""
SELECT  COALESCE(c.trade_name, COALESCE(c.corporate_name , "")) AS Nome, 
        COALESCE(count(DISTINCT pi.process_id), 0) as Processos, 
        COALESCE(tp.name, "") as Tipo  
from procon_uberlandia.process_involved pi
inner join procon_uberlandia.process p
on pi.process_id = p.id 
left join procon_uberlandia.type_process tp 
on p.type_process_id = tp.id 
Left JOIN procon_main.company c 
ON c.cnpj = pi.involved
where p.type_process_id in (1, 2, 3, 4, 5, 6) 
and pi.type_user_id = 1
and p.createdAt BETWEEN '{data_inicial} 00:00:00' and '{data_final} 23:59:59'
group by pi.involved, tp.id 
order by Processos DESC;
"""


"""
select pi.involved as "cnpj", count(DISTINCT pi.process_id) as "Processos", tp.name  as "Tipo"
from process_involved pi
inner join process p 
left join type_process tp 
on p.type_process_id = tp.id 
on pi.process_id = p.id
where pi.type_user_id = 1
and p.active = 1
and p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
group by pi.involved, tp.id 
order by Processos desc;
"""
"""
SELECT c.trade_name AS Nome, count(DISTINCT pi.process_id) as "Processos", tp.name  as "Tipo"
from procon_uberlandia.process_involved pi
inner join procon_uberlandia.process p 
left join procon_uberlandia.type_process tp 
on p.type_process_id = tp.id 
on pi.process_id = p.id
JOIN procon_main.company c ON c.cnpj = pi.involved
where pi.type_user_id = 1
and p.active = 1
and p.createdAt BETWEEN {data_inicial} 00:00:00' AND '{data_final} 23:59:59'
group by pi.involved, tp.id 
order by Processos desc;
"""

def query_triagens(data_inicial, data_final):
    return f"""
SELECT sa.name AS Area, ss.name AS Status, COUNT(s.id) AS Triagens FROM screening s
INNER JOIN screening_area sa ON sa.id = s.screening_area_id
INNER JOIN screening_status ss ON ss.id = s.screening_status_id
WHERE s.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59' 
GROUP BY sa.name, ss.name
ORDER BY COUNT(s.id) DESC


    """

def query_tempo_medio_triagem(data_inicial, data_final):
    return f"""
SELECT avg(timestampdiff(MINUTE,createdAt,updatedAt)) AS Tempo
FROM screening 
WHERE screening_status_id = 2
AND createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'

"""

def query_triagens_por_dia(data_inicial, data_final):
    return f"""
SELECT DAYOFWEEK(createdAt) AS dia_da_semana,
    CASE 
        WHEN DAYOFWEEK(createdAt) = 1 THEN 'Domingo'
        WHEN DAYOFWEEK(createdAt) = 2 THEN 'Segunda-feira'
        WHEN DAYOFWEEK(createdAt) = 3 THEN 'Terça-feira'
        WHEN DAYOFWEEK(createdAt) = 4 THEN 'Quarta-feira'
        WHEN DAYOFWEEK(createdAt) = 5 THEN 'Quinta-feira'
        WHEN DAYOFWEEK(createdAt) = 6 THEN 'Sexta-feira'
        WHEN DAYOFWEEK(createdAt) = 7 THEN 'Sábado'
    END AS nome_dia,
    COUNT(*) AS "Número de Triagens"
FROM screening
WHERE  screening.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY dia_da_semana
ORDER BY DAYOFWEEK(createdAt)

    """


def querry_triagens_por_hora(data_inicial, data_final):
    return f"""
 SELECT DATE_FORMAT(createdAt, '%H') AS Hora,
    COUNT(*) AS "Número de Triagens"
    
FROM screening
WHERE screening.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY hora;

"""


def querry_triagens_por_mes():
    return """
SELECT 
    DATE_FORMAT(createdAt, '%Y/%m') AS 'Mês/Ano',
    COUNT(*) AS "Número de Triagens"
FROM screening
WHERE DAYOFWEEK(createdAt) 
GROUP BY DATE_FORMAT(createdAt, '%Y/%m');

"""

def tempo_medio_resolucoes(id):

    return f"""

    SELECT 
        i.process_id,
        TIMESTAMPDIFF(DAY, i.created_at, a.archived_at) AS days_to_resolve,
        i.created_at AS creation_date,
        a.archived_at AS archived_date
    FROM 
        (
            -- Data de criação do processo (type_interaction_id = {id})
            SELECT 
                process_id, 
                MIN(createdAt) AS created_at
            FROM 
                interaction
            WHERE 
                type_interaction_id IN  {id} 
            GROUP BY 
                process_id
        ) AS i
    JOIN 
        (
            -- Menor data de arquivamento (type_interaction_id IN (...))
            SELECT 
                process_id, 
                MIN(createdAt) AS archived_at
            FROM 
                interaction
            WHERE 
                type_interaction_id IN (249, 257, 251, 111, 252, 201, 202, 276, 343)
            GROUP BY 
                process_id
        ) AS a
    ON 
        i.process_id = a.process_id;

    """

def tempo_medio_resolucoes_certo(data_inicial, data_final,id_criacao, id_arquivamento):

    return f"""

    SELECT 
        i.process_id,
        TIMESTAMPDIFF(DAY, i.created_at, a.archived_at) AS days_to_resolve,
        i.created_at AS creation_date,
        a.archived_at AS archived_date
    FROM 
        (
            -- Data de criação do processo (type_interaction_id = {id})
            SELECT 
                process_id, 
                MIN(createdAt) AS created_at
            FROM 
                interaction
            WHERE 
                type_interaction_id IN  {id_criacao} 
            GROUP BY 
                process_id
        ) AS i
    JOIN 
        (
            -- Menor data de arquivamento (type_interaction_id IN (...))
            SELECT 
                process_id, 
                MIN(createdAt) AS archived_at
            FROM 
                interaction
            WHERE 
                type_interaction_id IN {id_arquivamento} and createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
            GROUP BY 
                process_id
        ) AS a
    ON 
        i.process_id = a.process_id;

    """

def query_decisao_de_arquivamento(data_inicial, data_final):
    return f"""
SELECT ti.name AS "Interacao" ,Count(DISTINCT(i.process_id)) AS "Qtd" FROM interaction i
INNER JOIN type_interaction ti ON ti.id = i.type_interaction_id
WHERE i.type_interaction_id IN (276,278,300,343,344) and i.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
"""

def query_TACS(data_inicial, data_final):
    return f"""
SELECT c.trade_name AS "Empresa", i.title AS "Interação", p.process_number AS "Num Processo", DATE_FORMAT(i.createdAt, '%d/%m/%Y') AS "Data", i.type_interaction_id   FROM interaction i 
INNER JOIN type_interaction ti ON ti.id = i.type_interaction_id
INNER JOIN procon_main.company c ON c.cnpj = i.`to` 
INNER JOIN process p ON p.id = i.process_id
WHERE ti.name LIKE '% TAC%' and i.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'"""

def query_sacoes(data_inicial, data_final):
    return f"""SELECT c.trade_name AS "Empresa", i.title AS "Interação", p.process_number AS "Num Processo", DATE_FORMAT(i.createdAt, '%d/%m/%Y') AS "Data"   FROM interaction i 
INNER JOIN type_interaction ti ON ti.id = i.type_interaction_id
INNER JOIN procon_main.company c ON c.cnpj = i.`to` 
INNER JOIN process p ON p.id = i.process_id
WHERE i.type_interaction_id = 165 and i.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'"""