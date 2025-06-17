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

def query_conta_auto_constatacao(data_inicial, data_final):
    return f"""
    SELECT COUNT(*) FROM interaction i WHERE i.type_interaction_id = 7 and i.createdAt BETWEEN '{data_inicial} 00:00:00' and '{data_final} 23:59:59'"""



def query_conta_processo_especifico(id, data_inicial, data_final, tabela):
    return f"""
    select tp.name AS "Tipo de Processo", COUNT(p.id) AS "Numero de Processos" from process p 
inner join type_process tp 
on p.type_process_id = tp.id
inner join {tabela} x
on p.id = x.process_id
where p.createdAt BETWEEN '{data_inicial} 00:00:00' and '{data_final} 23:59:59' 
and p.type_process_id = {id}
group by tp.id; 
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


def query_pega_nome_empresa_lista(lista):
    cnpjs = ", ".join([f"'{cnpj}'" for cnpj in lista])
    return f"""
SELECT concat(trade_name, ' ') as Nome, cnpj FROM company c
WHERE c.cnpj IN ({cnpjs})
"""


def querry_classificacao(classifica, data_inicial, data_final):
    return f"""
    SELECT classification.name AS "Classificação", COUNT(process.id) AS "Numero de Processos"
    FROM classification
    JOIN process_classification ON classification.id = process_classification.classification_id{classifica}
    JOIN process ON process_classification.process_id = process.id
    WHERE process.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
    GROUP BY classification.name
    ORDER BY COUNT(process.id) DESC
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


def querry_tipo_involvido(data_inicial, data_final):
    return f"""
SELECT type_user.name AS "Tipo de Usuario", COUNT(process.id) AS "Numero de Processos"
FROM type_user
JOIN process_involved ON type_user.id = process_involved.type_user_id
JOIN process ON process_involved.process_id = process.id
WHERE process.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY type_user.name;
"""


def querry_reclamacoes_por_mes():
    return """
SELECT 
    DATE_FORMAT(createdAt, '%Y/%m') AS "Mês/Ano",
    COUNT(*) AS "Número de Processos"
FROM process
WHERE DAYOFWEEK(createdAt) 
GROUP BY DATE_FORMAT(createdAt, '%Y/%m');

SELECT 
    DATE_FORMAT(p.createdAt, '%Y/%m') AS "Mês/Ano",
    COUNT(p.id) AS "Número de Processos",
    o.name AS Origem
FROM process p
INNER JOIN origin o ON o.id = p.origin_id
WHERE DAYOFWEEK(p.createdAt) 
GROUP BY DATE_FORMAT(p.createdAt, '%Y/%m'), Origem;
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
order by Data ASC;
"""


def querry_reclamacoes_por_hora(data_inicial, data_final):
    return f"""
 SELECT DATE_FORMAT(createdAt, '%H') AS Hora,
    COUNT(*) AS "Número de Processos"
    
FROM process p
WHERE p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:00'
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


def querry_origem_processo(data_inicial, data_final):
    return f"""
SELECT origin.name AS Origem, COUNT(process.id) AS "Numero de Processos"
FROM origin
JOIN process ON origin.id = process.origin_id
WHERE process.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY origin.name
ORDER BY COUNT(process.id) DESC
"""


def reclamacao_por_operador(data_inicial, data_final):
    return f"""
SELECT
	c.name AS "Envolvido",
	COUNT(pin.process_id) AS Processos
FROM
	process_involved pin
inner JOIN procon_main.person c ON
	c.cpf = pin.involved
JOIN process p ON p.id = pin.process_id
WHERE
	pin.type_user_id in (6, 19)
	and c.name not like '%test%'
    AND p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY
	c.cpf
order by
	Processos DESC

"""


def query_empres_processos_ultima_interacao(data_inicial, data_final):
    return f"""
SELECT pin.involved as cnpj, COUNT(p.id) as Processos, ti.name AS tipo
FROM process p 
INNER JOIN interaction i ON i.process_id = p.id 
INNER JOIN process_involved pin ON pin.process_id = p.id 
INNER JOIN type_interaction ti ON ti.id = i.type_interaction_id 
WHERE i.id = (SELECT MAX(id) FROM interaction WHERE process_id = p.id) 
AND pin.type_user_id = 1 
AND p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY ti.name, pin.involved 
ORDER BY COUNT(p.id) DESC;
"""


def query_processos_mudaram_origem():
    return f"""
SELECT COUNT(i.id) AS Interações , ti.name AS Tipo, o.name AS Origem FROM interaction i
INNER JOIN type_interaction ti ON ti.id = i.type_interaction_id
INNER JOIN process p ON p.id = i.process_id
INNER JOIN origin o ON o.id = p.origin_id
WHERE i.type_interaction_id IN (172,173,174,175)
GROUP BY ti.name, o.name
ORDER BY COUNT(i.id) DESC
    """


def query_triagens(data_inicial, data_final):
    return f"""
SELECT sa.name AS Area, ss.name AS Status, COUNT(s.id) AS Triagens FROM screening s
INNER JOIN screening_area sa ON sa.id = s.screening_area_id
INNER JOIN screening_status ss ON ss.id = s.screening_status_id
WHERE s.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59' and s.screening_area_id = 1
GROUP BY sa.name, ss.name
ORDER BY COUNT(s.id) DESC


    """


def query_tempo_medio_triagem(data_inicial, data_final):
    return f"""
SELECT avg(timestampdiff(MINUTE,createdAt,updatedAt)) AS Tempo
FROM screening 
WHERE screening_status_id = 2 and screening_area_id = 1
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


####################################################################
############# Querys dash empresa###################################
####################################################################
def query_pega_nome_empresa(cnpj):
    return f"""
SELECT trade_name FROM company c
WHERE c.cnpj = {cnpj}
"""


def querry_empresa_conta_processo(table, id, data_inicial, data_final, cnpj):
    return f"""
SELECT
    type_process.name AS "Tipo de Processo",
    COALESCE(COUNT(process.id), 0) AS "Numero de Processos"
FROM
    type_process
INNER JOIN process ON
    type_process.id = process.type_process_id
INNER JOIN process_involved pin 
ON pin.process_id = process.id
inner join {table} x
on process.id = x.process_id
WHERE
    process.type_process_id = {id}
    AND process.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
    AND pin.involved = {cnpj}
GROUP BY
    type_process.name;
"""


def query_active_process_company(cnpj, data_inicial, data_final):
    return f"""
select 
CASE
	when p.active = 1 then 'Ativo'
	when p.active = 0 then 'Arquivado'
END as Status,
count(p.id) as "Numero de Processos"
from procon_uberlandia.process p 
inner join procon_uberlandia.process_involved pi
on p.id = pi.process_id 
where pi.involved = '{cnpj}'
and pi.type_user_id in (1, 2)
AND p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
group by p.active;
 """


def query_interacoes_empresa(data_inicial, data_final, cnpj):
    return f"""
SELECT ti.name AS "Interação", COUNT(DISTINCT(p.id)) AS "Número de Processos" FROM process p
INNER JOIN interaction i ON i.process_id = p.id
INNER JOIN type_interaction ti ON ti.id = i.type_interaction_id
INNER JOIN process_involved pin ON pin.process_id = p.id 
WHERE i.id = (SELECT MAX(id) FROM interaction WHERE process_id = p.id) 
AND p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
AND pin.involved = {cnpj}
GROUP BY ti.name
ORDER BY COUNT(DISTINCT(p.id)) DESC 
LIMIT 20

"""


def querry_origem_processo_empresa_especifica(data_inicial, data_final, cnpj):
    return f"""
SELECT origin.name AS Origem, COUNT(process.id) AS "Numero de Processos"
FROM origin
JOIN process ON origin.id = process.origin_id
JOIN process_involved pin ON pin.process_id = process.id
WHERE process.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
AND pin.involved = {cnpj}
GROUP BY origin.name;
"""


def querry_classificaca_empresa_especifica(classifica, data_inicial, data_final, cnpj):
    return f"""
    SELECT classification.name AS "Classificação", COUNT(process.id) AS "Numero de Processos"
    FROM classification
    JOIN process_classification ON classification.id = process_classification.classification_id{classifica}
    JOIN process ON process_classification.process_id = process.id
    JOIN process_involved pin ON pin.process_id = process.id
    WHERE process.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
    AND pin.involved = {cnpj}
    GROUP BY classification.name;
"""


def querry_classifica_empresa(data_inicial, data_final, cnpj):
    return f"""
SELECT cl1.name as "Classificação 1", cl2.name as "Classificação 2", cl3.name as "Classificação 3", cl4.name as "Classificação 4", COUNT(p.id) as Total
FROM process p
INNER JOIN process_classification pc ON pc.process_id = p.id
INNER JOIN classification cl1 ON cl1.id = pc.classification_id1
INNER JOIN classification cl2 ON cl2.id = pc.classification_id2
INNER JOIN classification cl3 ON cl3.id = pc.classification_id3
INNER JOIN classification cl4 ON cl4.id = pc.classification_id4
INNER JOIN process_involved i ON i.process_id = p.id
WHERE i.involved = {cnpj}
AND p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY cl1.name, cl2.name, cl3.name, cl4.name

ORDER BY COUNT(p.id) DESC
limit 30

"""


def query_empresa_status_interacao(cnpj):
    return f"""
SELECT tpe.name as Status, ti.name as Tipo, COUNT(p.id) as Total FROM process p 
INNER JOIN interaction i ON i.process_id = p.id
INNER JOIN type_interaction ti ON ti.id = i.type_interaction_id
INNER JOIN interaction_expiration ie ON ie.interaction_id = i.id
INNER JOIN interaction_expiration_status tpe ON tpe.id = ie.interaction_expiration_status_id
WHERE i.`to`={cnpj} AND tpe.id IN (1,3,4)
GROUP BY tpe.name, ti.name
ORDER BY COUNT(p.id) DESC

    """


def query_processos_mes_empresa(cnpj):
    return f"""
    SELECT 
        DATE_FORMAT(p.createdAt, '%Y/%m') AS mes_ano,
        COUNT(p.id) AS "Numero de Processos"
    FROM process p
    JOIN process_involved pin ON pin.process_id = p.id
    WHERE pin.involved = {cnpj}
    GROUP BY mes_ano;
    
    """


def query_conta_processo_aberto_empresa(id, tabela, cnpj):
    return f"""
    select
	count(*) as "Número de Interações",
	createdAt as "Data",
    name as "Interação"
from
	(
	select
		i.process_id,
		DATE_FORMAT(i.createdAt, '%m/%Y') as createdAt,
		ti.name
	from
		procon_uberlandia.interaction i
    inner join {tabela} x
    on i.process_id = x.process_id
    inner join procon_uberlandia.process_involved pi
    on i.process_id = pi.process_id
    inner join procon_uberlandia.type_interaction ti 
    on i.type_interaction_id = ti.id
	where
		i.type_interaction_id in {id}
        and
        pi.involved = '{cnpj}'
        and 
        pi.type_user_id in (1, 2)
	group by
		i.process_id
) as x
GROUP by createdAt; 
"""


def query_interaction_response(cnpj):
    return f"""
    select 
    ies.name as "Status", 
    count(i.id) as "Número de Interações" 
    from procon_uberlandia.interaction i 
inner join procon_uberlandia.interaction_expiration ie 
on i.id = ie.interaction_id 
inner join procon_uberlandia.interaction_expiration_status ies 
on ie.interaction_expiration_status_id = ies.id 
where i.`to` = '{cnpj}'
and i.type_user_id_to in (1, 2)
group by ies.name;
"""


def query_resolution_company(
    cnpj,
):
    return f"""
    select count(i.id) as "Número de Interações",
ti.name as "Interação"
from procon_uberlandia.interaction i 
inner join procon_uberlandia.type_interaction ti 
on i.type_interaction_id = ti.id
where i.type_interaction_id in (249, 295, 201, 251, 32)
and i.`to` = '{cnpj}'
group by ti.id;
"""


def query_process_resolution_company(cnpj):
    return f"""
select
	count(p.id) as "Número de Processos",
	concat('Sem resolução') as "Status"
from
	procon_uberlandia.process p
inner join procon_uberlandia.process_involved pi
on
	p.id = pi.process_id
where
	pi.involved = '{cnpj}'
	and pi.type_user_id in (1, 2)
	and p.id not in (
	select
		i.process_id
	from
		procon_uberlandia.interaction i
	where
		i.type_interaction_id in (249, 295, 201, 251, 32)
			and i.`to` = '{cnpj}'
)
union
select
	count(p.id) as "Número de Processos",
	concat('Com resolução') as "Status"
from
	procon_uberlandia.process p
inner join procon_uberlandia.process_involved pi
on
	p.id = pi.process_id
where
	pi.involved = '{cnpj}'
	and pi.type_user_id in (1, 2)
	and p.id in (
	select
		i.process_id
	from
		procon_uberlandia.interaction i
	where
		i.type_interaction_id in (249, 295, 201, 251, 32)
			and i.`to` = '{cnpj}'
);
"""


def query_nome_tipo_processo():
    return f"""
    SELECT id, name FROM type_process
    WHERE id <5 and id >0   """


def query_pega_ids_processos(cnpj, tipo):
    return f"""
    SELECT p.id FROM  process p
    JOIN process_involved pin ON pin.process_id =p.id
    WHERE pin.involved = {cnpj}
    AND p.type_process_id = {tipo}
    """


def query_informacoes_processos(tabela, lista, data_inicial, data_final):
    ids = ", ".join([f"'{id}'" for id in lista])

    return f"""
    SELECT *
    FROM (
        SELECT 
               CONCAT(
                   DATE_FORMAT(p.createdAt, '%Y.%m'), '.', -- Ano e mês
                   '0399.',  -- Padrão
                   LPAD(p.origin_id, 3, '0'), '.',  -- p.origin com 3 dígitos
                   LPAD(p.process_number, 5, '0')  -- p.process_number com 5 dígitos
               ) AS 'Numero do Processo',
               pind.value AS Valor, 
               inte.title AS 'Interação', 
               ti.name AS 'Tipo de interação', 
               DATE_FORMAT(inte.createdAt, '%d-%m-%Y') AS Data,
               ROW_NUMBER() OVER (PARTITION BY pind.process_id ORDER BY inte.createdAt DESC) AS rn
        FROM {tabela} pind
        INNER JOIN process p ON p.id = pind.process_id
        JOIN interaction inte ON inte.process_id = p.id
        JOIN type_interaction ti ON ti.id = inte.type_interaction_id
        WHERE pind.process_id IN ({ids})
          AND p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
    ) sub
    WHERE rn = 1;
    """


def query_informacoes_processos_2(tabela, lista, data_inicial, data_final):
    ids = ", ".join([f"'{id}'" for id in lista])

    return f"""
    SELECT *
    FROM (
        SELECT 
               CONCAT(
                   DATE_FORMAT(p.createdAt, '%Y.%m'), '.',  -- Ano e mês
                   '0399.',  -- Padrão
                   LPAD(p.origin_id, 3, '0'), '.',  -- p.origin com 3 dígitos
                   LPAD(p.process_number, 5, '0')  -- p.process_number com 5 dígitos
               ) AS 'Numero do Processo',
               
               inte.title AS 'Interação', 
               ti.name AS 'Tipo de interação', 
               DATE_FORMAT(inte.createdAt, '%d-%m-%Y') AS Data,
               ROW_NUMBER() OVER (PARTITION BY pind.process_id ORDER BY inte.createdAt DESC) AS rn
        FROM {tabela} pind
        INNER JOIN process p ON p.id = pind.process_id
        JOIN interaction inte ON inte.process_id = p.id
        JOIN type_interaction ti ON ti.id = inte.type_interaction_id
        WHERE pind.process_id IN ({ids})
          AND pind.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
    ) sub
    WHERE rn = 1;
    """


##########################################################################################


def denunciados_por_bairro():
    return """
SELECT ad.neighborhood AS "Bairro", COUNT(p.id) AS "Numero de Processos"
FROM process p 
JOIN process_involved pin ON pin.process_id = p.id
JOIN procon_main.company c ON c.cnpj = pin.involved
JOIN procon_main.address ad ON c.address_id = ad.id
GROUP BY ad.neighborhood
"""


def denunciantee_por_bairro():
    return """
SELECT ad.neighborhood AS "Bairro", COUNT(p.id) AS "Numero de Processos"
FROM process p 
JOIN process_involved pin ON pin.process_id = p.id
JOIN procon_main.person per ON per.cpf = pin.involved
JOIN procon_main.address ad ON per.address_id = ad.id
WHERE pin.type_user_id IN (4,6,12,18,19)
GROUP BY ad.neighborhood


"""


########################################################
#####Querys relátorios funcionarios#####################
########################################################


def query_atendimentos_saneamento_funcionarios_mes(data_inicial, data_final, ids):
    return f"""
SELECT 
    per.name as Nome,
    SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '01' THEN 1 ELSE 0 END) AS Janeiro,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '02' THEN 1 ELSE 0 END) AS Fevereiro,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '03' THEN 1 ELSE 0 END) AS Março,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '04' THEN 1 ELSE 0 END) AS Abril,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '05' THEN 1 ELSE 0 END) AS Maio,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '06' THEN 1 ELSE 0 END) AS Junho,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '07' THEN 1 ELSE 0 END) AS Julho,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '08' THEN 1 ELSE 0 END) AS Agosto,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '09' THEN 1 ELSE 0 END) AS Setembro,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '10' THEN 1 ELSE 0 END) AS Outubro,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '11' THEN 1 ELSE 0 END) AS Novembro,
	SUM(CASE WHEN DATE_FORMAT(p.createdAt, '%m') = '12' THEN 1 ELSE 0 END) AS Dezembro,
    COUNT(p.id) AS Total
FROM 
    procon_main.person per
    INNER JOIN process_involved pin ON pin.involved = per.cpf
    INNER JOIN process p ON p.id = pin.process_id
    INNER JOIN procon_main.sec_users_groups sug ON sug.login = per.cpf
WHERE 
    pin.type_user_id IN {ids}
    AND sug.group_id = 36
    AND p.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
GROUP BY 
    per.name
ORDER BY 
    COUNT(p.id) DESC;

"""


def query_atendimentos_saneamento_interacoes(data_inicial, data_final, ids):
    return f"""
select
	su.name as Nome,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '01' THEN 1 ELSE 0 END) AS Janeiro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '02' THEN 1 ELSE 0 END) AS Fevereiro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '03' THEN 1 ELSE 0 END) AS Março,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '04' THEN 1 ELSE 0 END) AS Abril,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '05' THEN 1 ELSE 0 END) AS Maio,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '06' THEN 1 ELSE 0 END) AS Junho,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '07' THEN 1 ELSE 0 END) AS Julho,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '08' THEN 1 ELSE 0 END) AS Agosto,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '09' THEN 1 ELSE 0 END) AS Setembro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '10' THEN 1 ELSE 0 END) AS Outubro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '11' THEN 1 ELSE 0 END) AS Novembro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '12' THEN 1 ELSE 0 END) AS Dezembro,
	count(i.id) as Total
from
	interaction i
inner join procon_main.sec_users_groups sug 
on
	i.`from` = sug.login
inner join procon_main.sec_users su 
on
	sug.login = su.login
where
	i.type_interaction_id in {ids}
	and sug.group_id = 36

    and i.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
group by
	i.`from`
order by Total desc;
"""


def query_atendimentos_saneamento_funcionarios_audiencia(data_inicial, data_final):
    return f"""
select
	su.name as Nome,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '01' THEN 1 ELSE 0 END) AS Janeiro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '02' THEN 1 ELSE 0 END) AS Fevereiro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '03' THEN 1 ELSE 0 END) AS Março,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '04' THEN 1 ELSE 0 END) AS Abril,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '05' THEN 1 ELSE 0 END) AS Maio,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '06' THEN 1 ELSE 0 END) AS Junho,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '07' THEN 1 ELSE 0 END) AS Julho,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '08' THEN 1 ELSE 0 END) AS Agosto,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '09' THEN 1 ELSE 0 END) AS Setembro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '10' THEN 1 ELSE 0 END) AS Outubro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '11' THEN 1 ELSE 0 END) AS Novembro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '12' THEN 1 ELSE 0 END) AS Dezembro,
	count(i.id) as Total
from
	interaction i
inner join procon_main.sec_users_groups sug 
on
	i.`from` = sug.login
inner join procon_main.sec_users su 
on
	sug.login = su.login
where
	i.type_interaction_id in (42)
	and sug.group_id = 36

    and i.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
group by
	i.`from`
order by Total desc;
"""


def query_atendimentos_saneamento_funcionarios_resolvido(data_inicial, data_final, ids):
    return f"""
select
	su.name as Nome,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '01' THEN 1 ELSE 0 END) AS Janeiro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '02' THEN 1 ELSE 0 END) AS Fevereiro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '03' THEN 1 ELSE 0 END) AS Março,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '04' THEN 1 ELSE 0 END) AS Abril,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '05' THEN 1 ELSE 0 END) AS Maio,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '06' THEN 1 ELSE 0 END) AS Junho,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '07' THEN 1 ELSE 0 END) AS Julho,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '08' THEN 1 ELSE 0 END) AS Agosto,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '09' THEN 1 ELSE 0 END) AS Setembro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '10' THEN 1 ELSE 0 END) AS Outubro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '11' THEN 1 ELSE 0 END) AS Novembro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '12' THEN 1 ELSE 0 END) AS Dezembro,
	count(DISTINCT c.process_id) as Total
from
	(select p.id as process_id,
i.`from`,
i.createdAt
from process p 
inner join interaction i 
on p.id = i.process_id 
where i.type_interaction_id in ({ids}) and i.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
group by p.id  
order by i.id) c
inner join procon_main.sec_users_groups sug 
on
	c.`from` = sug.login
inner join procon_main.sec_users su 
on
	sug.login = su.login
where
	sug.group_id = 36
	GROUP  by c.`from`
order by Total desc;
"""


def query_atendimentos_saneamento_funcionarios_arquivado(data_inicial, data_final, ids):
    return f"""
select
	su.name as Nome,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '01' THEN 1 ELSE 0 END) AS Janeiro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '02' THEN 1 ELSE 0 END) AS Fevereiro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '03' THEN 1 ELSE 0 END) AS Março,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '04' THEN 1 ELSE 0 END) AS Abril,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '05' THEN 1 ELSE 0 END) AS Maio,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '06' THEN 1 ELSE 0 END) AS Junho,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '07' THEN 1 ELSE 0 END) AS Julho,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '08' THEN 1 ELSE 0 END) AS Agosto,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '09' THEN 1 ELSE 0 END) AS Setembro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '10' THEN 1 ELSE 0 END) AS Outubro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '11' THEN 1 ELSE 0 END) AS Novembro,
	SUM(CASE WHEN DATE_FORMAT(c.createdAt, '%m') = '12' THEN 1 ELSE 0 END) AS Dezembro,
	count(DISTINCT c.process_id) as Total
from
	(select p.id as process_id,
i.`from`,
i.createdAt
from process p 
inner join interaction i 
on p.id = i.process_id 
where i.type_interaction_id in {ids} and i.createdAt BETWEEN '{data_inicial} 00:00:00' AND '{data_final} 23:59:59'
group by p.id 
order by i.id) c
inner join procon_main.sec_users_groups sug 
on
	c.`from` = sug.login
inner join procon_main.sec_users su 
on
	sug.login = su.login
where
	sug.group_id = 36
	GROUP  by c.`from`
order by Total desc;
"""


def query_atendimentos_funcionario_atendimento_mes(data_inicial, data_final, ids):
    return f"""
select
	su.name as Nome,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '01' THEN 1 ELSE 0 END) AS Janeiro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '02' THEN 1 ELSE 0 END) AS Fevereiro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '03' THEN 1 ELSE 0 END) AS Março,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '04' THEN 1 ELSE 0 END) AS Abril,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '05' THEN 1 ELSE 0 END) AS Maio,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '06' THEN 1 ELSE 0 END) AS Junho,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '07' THEN 1 ELSE 0 END) AS Julho,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '08' THEN 1 ELSE 0 END) AS Agosto,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '09' THEN 1 ELSE 0 END) AS Setembro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '10' THEN 1 ELSE 0 END) AS Outubro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '11' THEN 1 ELSE 0 END) AS Novembro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '12' THEN 1 ELSE 0 END) AS Dezembro,
	count(i.id) as Total
from
	interaction i
inner join procon_main.sec_users_groups sug 
on
	i.`from` = sug.login
inner join procon_main.sec_users su 
on
	sug.login = su.login
where
	i.type_interaction_id in {ids}
	and sug.group_id = 31
    and i.createdAt BETWEEN '{data_inicial}' AND '{data_final} 23:59:59'
group by
	i.`from`
order by Total desc;
"""


def query_faleprocon(data_inicial, data_final, ids):
    return f"""
select
	su.name as Nome,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '01' THEN 1 ELSE 0 END) AS Janeiro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '02' THEN 1 ELSE 0 END) AS Fevereiro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '03' THEN 1 ELSE 0 END) AS Março,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '04' THEN 1 ELSE 0 END) AS Abril,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '05' THEN 1 ELSE 0 END) AS Maio,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '06' THEN 1 ELSE 0 END) AS Junho,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '07' THEN 1 ELSE 0 END) AS Julho,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '08' THEN 1 ELSE 0 END) AS Agosto,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '09' THEN 1 ELSE 0 END) AS Setembro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '10' THEN 1 ELSE 0 END) AS Outubro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '11' THEN 1 ELSE 0 END) AS Novembro,
	SUM(CASE WHEN DATE_FORMAT(i.createdAt, '%m') = '12' THEN 1 ELSE 0 END) AS Dezembro,
	count(i.id) as Total
from
	interaction i
inner join procon_main.sec_users_groups sug 
on
	i.`from` = sug.login
inner join procon_main.sec_users su 
on
	sug.login = su.login
where
	i.type_interaction_id in {ids}
	and sug.group_id = 41
    and i.createdAt BETWEEN '{data_inicial}' AND '{data_final} 23:59:59'
group by
	i.`from`
order by Total desc;
"""


def pega_tipo_interacoes():
    return """
SELECT id, name FROM type_interaction
"""


def pega_grupos_funcionarios():
    return """
SELECT * FROM procon_main.sec_groups 
"""


def pega_nome_funcionario(id):
    return f"""

SELECT p.name, sug.login FROM procon_main.person p 
INNER JOIN procon_main.sec_users_groups sug ON sug.login = p.cpf
INNER JOIN procon_main.sec_users su ON su.login = sug.login
WHERE su.active = 'Y'
AND sug.group_id = {id}


"""


def pega_todas_interacoes_funcionario(data_inicial, data_final, cpf):
    return f"""
    
SELECT ti.name as Nome, COUNT(i.id) as 'Quantidade de interações' FROM interaction i
INNER JOIN type_interaction ti ON ti.id = i.type_interaction_id
WHERE i.`from` = '{cpf}' and i.createdAt BETWEEN '{data_inicial}' AND '{data_final} 23:59:59'
GROUP BY i.type_interaction_id
ORDER BY COUNT(i.id) DESC


"""


def pega_ultimas_interacoes_funcionario(data_inicial, data_final, cpf):
    return f"""
WITH ultima_interacao AS (
    SELECT 
        i.id,
        i.type_interaction_id, 
        i.`from`,
        i.createdAt,
        ROW_NUMBER() OVER (PARTITION BY i.process_id ORDER BY i.createdAt DESC) AS row_num
    FROM interaction i
)
SELECT 
    ti.name as Nome, 
    COUNT(ui.id) as 'Quantidade de interações' 
FROM ultima_interacao ui
INNER JOIN type_interaction ti ON ti.id = ui.type_interaction_id
WHERE ui.`from` = '{cpf}' 
    AND ui.row_num = 1 and ui.createdAt BETWEEN '{data_inicial}' AND '{data_final} 23:59:59'
GROUP BY ti.name
ORDER BY COUNT(ui.id) DESC;
"""


def pega_interacoes_mes_funcionario(data_inicial, data_final, cpf):
    data_inicial = (datetime.now() - timedelta(days=90)).strftime('%Y-%m-%d')

    return f"""
SELECT 
    DATE_FORMAT(i.createdAt, '%Y/%m') AS mes_ano,
    COUNT(*) AS "Numero de Interações"
FROM interaction i 
WHERE i.`from`='{cpf}' and i.createdAt BETWEEN '{data_inicial}' AND '{data_final} 23:59:59'
GROUP BY mes_ano;
"""

def pega_interacoes_dia_funcionario(data_inicial, data_final, cpf):
    return f"""
SELECT 
    DATE_FORMAT(i.createdAt, '%Y/%m/%d') AS dia,
    COUNT(*) AS "Numero de Interações"
FROM interaction i 
WHERE i.`from`='{cpf}' and i.createdAt BETWEEN '{data_inicial}' AND '{data_final} 23:59:59'
GROUP BY dia;
"""
def pega_interacoes_mes_funcionario_sem_filtro(cpf):
    return f"""
SELECT 
    DATE_FORMAT(i.createdAt, '%Y/%m') AS mes_ano,
    COUNT(*) AS "Numero de Interações"
FROM interaction i 
WHERE i.`from`='{cpf}' 
GROUP BY DATE_FORMAT(i.createdAt, '%Y/%m')
ORDER BY mes_ano;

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
WHERE type_interaction_id IN (249, 257, 251, 111, 252) AND i.createdAt BETWEEN '{data_inicial}' AND '{data_final} 23:59:59')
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
WHERE mc.start_date BETWEEN '{data_inicial}' AND '{data_final}'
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

def validate_user_session(session):
    return f"""
SELECT sug.login as session, su.login, sug.group_id 
FROM procon_main.sec_users su
LEFT JOIN procon_main.sec_users_groups sug
ON su.login = sug.login
WHERE sug.login = {session}
AND sug.group_id IN (1, 37, 42);
"""
